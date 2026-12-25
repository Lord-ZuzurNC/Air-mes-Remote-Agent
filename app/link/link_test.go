package link

import (
	"bufio"
	"context"
	"io"
	"net"
	"net/http/httptest"
	"os/exec"
	"reflect"
	"strings"
	"testing"
	"time"

	"tailscale.com/ipn/store/mem"
	"tailscale.com/net/netns"
	"tailscale.com/tailcfg"
	"tailscale.com/tsnet"
	"tailscale.com/tstest/integration"
	"tailscale.com/tstest/integration/testcontrol"
	"tailscale.com/types/logger"
)

type states chan [2]string

func (s states) OnState(state, url string) { s <- [2]string{state, url} }
func (s states) OnProblem(message string)  { s <- [2]string{"problem", message} }

type recorder struct {
	seen       []string
	onApproval func(number int)
}

func (r *recorder) OnApproval(n int, action, details string) {
	r.seen = append(r.seen, "approval "+action)
	if r.onApproval != nil {
		r.onApproval(n)
	}
}
func (r *recorder) OnApprovalClosed(_ int, accepted bool) {
	r.seen = append(r.seen, map[bool]string{true: "accepted", false: "refused"}[accepted])
}
func (r *recorder) OnAnswer(text string)   { r.seen = append(r.seen, "answer "+text) }
func (r *recorder) OnError(message string) { r.seen = append(r.seen, "error "+message) }

// A tailnet on this machine, with the real bridge behind a device named "pc".
func TestTailnetToBridge(t *testing.T) {
	netns.SetEnabled(false)
	control := &testcontrol.Server{
		DERPMap:        integration.RunDERPAndSTUN(t, logger.Discard, "127.0.0.1"),
		DNSConfig:      &tailcfg.DNSConfig{Proxied: true},
		MagicDNSDomain: "example.ts.net",
		Logf:           logger.Discard,
	}
	control.HTTPTestServer = httptest.NewServer(control)
	t.Cleanup(control.HTTPTestServer.Close)
	url := control.HTTPTestServer.URL

	pc := &tsnet.Server{Dir: t.TempDir(), ControlURL: url, Hostname: "pc", Store: new(mem.Store), Ephemeral: true, UserLogf: logger.Discard}
	t.Cleanup(func() { pc.Close() })
	ctx, cancel := context.WithTimeout(context.Background(), time.Minute)
	defer cancel()
	if _, err := pc.Up(ctx); err != nil {
		t.Fatal(err)
	}
	listener, err := pc.Listen("tcp", ":"+port)
	if err != nil {
		t.Fatal(err)
	}
	forward(listener, startBridge(t))

	control.RequireAuth = true // the phone signs in through a web page
	seen := make(states, 100)
	l, err := Start(t.TempDir(), "ara", url, nil, seen)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(l.Close)
	for signedIn := false; ; {
		s := next(t, seen)
		if s[0] == "Running" {
			break
		}
		if s[1] != "" && !signedIn {
			signedIn = control.CompleteAuth(s[1])
		}
	}
	for deadline := time.Now().Add(20 * time.Second); ; time.Sleep(100 * time.Millisecond) {
		names, err := l.Computers()
		if err == nil && names == "pc" {
			break
		}
		if time.Now().After(deadline) {
			t.Fatalf("computers: %q, %v", names, err)
		}
	}

	ask := func(token, text string, onApproval func(int)) []string {
		r := &recorder{onApproval: onApproval}
		l.Ask("pc", token, text, r)
		return r.seen
	}
	answer := func(accept bool) func(int) {
		return func(n int) {
			if err := l.Approve("pc", "secret", n, accept); err != nil {
				t.Error(err)
			}
		}
	}
	expect(t, ask("secret", "hello", nil), "answer Mode default")
	expect(t, ask("wrong", "hello", nil), "error token")
	expect(t, ask("secret", "act", answer(true)), "approval rm a.txt", "accepted", "answer once")
	expect(t, ask("secret", "act", answer(false)), "approval rm a.txt", "refused", "answer no")
	expect(t, ask("secret", "act", func(int) { l.Stop() }), "approval rm a.txt", "error stopped")
	time.Sleep(500 * time.Millisecond) // the bridge sees the cut
	if err := l.NewConversation("pc", "secret"); err != nil {
		t.Error(err)
	}
	silence = time.Second
	expect(t, ask("secret", "wait", nil), "error silent")

	r := &recorder{}
	l.Ask("example.com", "secret", "hello", r) // not on the tailnet: the token must not leave
	expect(t, r.seen, "error unreachable")
}

func TestParseInterfaces(t *testing.T) {
	list, err := parseInterfaces("wlan0 30 1500 19 192.168.1.5/24 fe80::1/64\nrmnet0 4 1400 1\n")
	if err != nil {
		t.Fatal(err)
	}
	addresses, _ := list[0].Addrs()
	if len(list) != 2 || len(addresses) != 2 || addresses[0].String() != "192.168.1.5/24" || !list[0].IsUp() || list[1].AltAddrs == nil {
		t.Errorf("got %+v", list)
	}
	if _, err := parseInterfaces("wlan0 x 1500 19"); err == nil {
		t.Error("accepted a bad line")
	}
}

func TestVisible(t *testing.T) {
	if got := visible("rm a\u202Etxt\r\n\té"); got != "rm a\\u{202E}txt\\u{D}\n\té" {
		t.Errorf("got %q", got)
	}
}

func startBridge(t *testing.T) string {
	cmd := exec.Command("node", "testdata/bridge.mjs")
	in, _ := cmd.StdinPipe()
	out, _ := cmd.StdoutPipe()
	if err := cmd.Start(); err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { in.Close(); cmd.Wait() })
	line, err := bufio.NewReader(out).ReadString('\n')
	if err != nil {
		t.Fatal(err)
	}
	return "127.0.0.1:" + strings.TrimSpace(line)
}

func forward(listener net.Listener, to string) {
	go func() {
		for {
			from, err := listener.Accept()
			if err != nil {
				return
			}
			go func() {
				defer from.Close()
				dest, err := net.Dial("tcp", to)
				if err != nil {
					return
				}
				defer dest.Close()
				go func() { io.Copy(dest, from); dest.Close() }()
				io.Copy(from, dest)
			}()
		}
	}()
}

func next(t *testing.T, seen states) [2]string {
	select {
	case s := <-seen:
		return s
	case <-time.After(20 * time.Second):
		t.Fatal("no state")
		panic("unreachable")
	}
}

func expect(t *testing.T, got []string, want ...string) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("got %q, want %q", got, want)
	}
}
