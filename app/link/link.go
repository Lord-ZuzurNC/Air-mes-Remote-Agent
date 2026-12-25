// Package link puts the app on the user's tailnet, without Android's VPN slot, and talks to the bridge.
// Its API is limited to the types gomobile can turn into Kotlin.
package link

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/netip"
	"os"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"
	"unicode"

	"tailscale.com/envknob"
	"tailscale.com/ipn"
	"tailscale.com/ipn/ipnstate"
	"tailscale.com/net/netmon"
	"tailscale.com/tsnet"
)

const port = "8765"

// The bridge says that it is working every 10 s.
var silence = 30 * time.Second

// Errors the app shows in the user's language. Any other text comes from the bridge or from Tailscale.
var (
	errUnreachable = errors.New("unreachable")
	errToken       = errors.New("token")
	errBusy        = errors.New("busy")
	errSilent      = errors.New("silent")
	errStopped     = errors.New("stopped")
)

// Phone gives what Android refuses to native code.
type Phone interface {
	// Interfaces has one line per network interface: name, index, MTU, flags (net.Flags), then its addresses.
	Interfaces() string
	DefaultInterface() string
}

type Watcher interface {
	// OnState gets an ipn.State name, and the page to open when it is NeedsLogin.
	OnState(state, loginURL string)
	OnProblem(message string)
}

type Events interface {
	OnApproval(number int, action, details string)
	OnApprovalClosed(number int, accepted bool)
	OnAnswer(text string)
	OnError(message string)
}

type Tailnet struct {
	server *tsnet.Server
	cancel context.CancelFunc
	ctx    context.Context

	mu   sync.Mutex
	stop context.CancelCauseFunc // the question in progress
}

// Start joins the tailnet. controlURL is empty for Tailscale, or the address of a Headscale server.
func Start(dir, name, controlURL string, phone Phone, watcher Watcher) (*Tailnet, error) {
	envknob.SetNoLogsNoSupport() // or tsnet sends its logs to Tailscale
	if err := os.MkdirAll(dir, 0o700); err != nil {
		return nil, err
	}
	os.Setenv("TS_LOGS_DIR", dir) // Android has none of the default places
	if phone != nil {
		netmon.RegisterInterfaceGetter(func() ([]netmon.Interface, error) { return parseInterfaces(phone.Interfaces()) })
		setDefaultInterface(phone.DefaultInterface())
	}
	server := &tsnet.Server{Dir: dir, Hostname: name, ControlURL: controlURL, UserLogf: func(string, ...any) {}}
	client, err := server.LocalClient() // starts the server
	if err != nil {
		return nil, err
	}
	ctx, cancel := context.WithCancel(context.Background())
	bus, err := client.WatchIPNBus(ctx, ipn.NotifyInitialState)
	if err != nil {
		cancel()
		server.Close()
		return nil, err
	}
	go func() {
		defer bus.Close()
		var state, loginURL string
		for {
			n, err := bus.Next()
			if err != nil {
				if ctx.Err() == nil {
					watcher.OnProblem(err.Error())
				}
				return
			}
			if n.ErrMessage != nil {
				watcher.OnProblem(*n.ErrMessage)
			}
			if n.State == nil && n.BrowseToURL == nil {
				continue
			}
			if n.State != nil {
				state = n.State.String()
			}
			if n.BrowseToURL != nil {
				loginURL = *n.BrowseToURL
			}
			if state != ipn.NeedsLogin.String() {
				loginURL = ""
			}
			watcher.OnState(state, loginURL)
		}
	}()
	return &Tailnet{server: server, ctx: ctx, cancel: cancel}, nil
}

// Leave signs the phone out of the tailnet.
func (l *Tailnet) Leave() {
	if client, err := l.server.LocalClient(); err == nil {
		ctx, cancel := context.WithTimeout(l.ctx, 10*time.Second)
		client.Logout(ctx)
		cancel()
	}
	l.Close()
}

func (l *Tailnet) Close() {
	l.cancel()
	l.server.Close()
}

// NetworkChanged must be called when the phone changes network: Android does not tell native code.
func (l *Tailnet) NetworkChanged(defaultInterface string) {
	setDefaultInterface(defaultInterface)
	l.server.Sys().NetMon.Get().InjectEvent()
}

// Computers lists the other devices of the tailnet, one name per line, those online first.
func (l *Tailnet) Computers() (string, error) {
	peers, err := l.peers()
	if err != nil {
		return "", err
	}
	slices.SortFunc(peers, func(a, b *ipnstate.PeerStatus) int {
		if a.Online != b.Online {
			if a.Online {
				return -1
			}
			return 1
		}
		return strings.Compare(shortName(a), shortName(b))
	})
	names := make([]string, len(peers))
	for i, p := range peers {
		names[i] = shortName(p)
	}
	return strings.Join(names, "\n"), nil
}

// Ask sends a question and returns once it is answered, failed or stopped.
func (l *Tailnet) Ask(computer, token, text string, events Events) {
	ctx, stop := context.WithCancelCause(l.ctx)
	defer stop(nil)
	l.mu.Lock()
	if l.stop != nil {
		l.mu.Unlock()
		events.OnError(errBusy.Error())
		return
	}
	l.stop = stop
	l.mu.Unlock()
	defer func() {
		l.mu.Lock()
		l.stop = nil
		l.mu.Unlock()
	}()

	if err := l.ask(ctx, stop, computer, token, text, events); err != nil {
		if cause := context.Cause(ctx); cause != nil {
			err = cause
		}
		events.OnError(err.Error())
	}
}

func (l *Tailnet) ask(ctx context.Context, stop context.CancelCauseFunc, computer, token, text string, events Events) error {
	watchdog := time.AfterFunc(silence, func() { stop(errSilent) })
	defer watchdog.Stop()
	response, err := l.post(ctx, computer, token, "/ask", map[string]any{"text": text})
	if err != nil {
		return err
	}
	defer response.Body.Close()
	lines := json.NewDecoder(response.Body)
	for {
		var event struct {
			Type, Action, Text, Message string
			Number                      int
			Accepted                    bool
			Details                     json.RawMessage
		}
		if err := lines.Decode(&event); err != nil {
			return errUnreachable // cut before the answer
		}
		watchdog.Reset(silence)
		switch event.Type {
		case "approval":
			var details bytes.Buffer
			json.Indent(&details, event.Details, "", "  ")
			events.OnApproval(event.Number, visible(event.Action), visible(details.String()))
		case "approval_closed":
			events.OnApprovalClosed(event.Number, event.Accepted)
		case "answer":
			events.OnAnswer(event.Text)
			return nil
		case "error":
			return errors.New(event.Message)
		}
	}
}

// visible spells out characters that could make an action look like another one on screen.
func visible(text string) string {
	var b strings.Builder
	for _, r := range text {
		if r != '\n' && r != '\t' && !unicode.IsGraphic(r) {
			fmt.Fprintf(&b, "\\u{%X}", r)
		} else {
			b.WriteRune(r)
		}
	}
	return b.String()
}

// Stop cancels the question in progress. The bridge then cancels the agent's work.
func (l *Tailnet) Stop() {
	l.mu.Lock()
	defer l.mu.Unlock()
	if l.stop != nil {
		l.stop(errStopped)
	}
}

func (l *Tailnet) Approve(computer, token string, number int, accept bool) error {
	return l.call(computer, token, "/approval", map[string]any{"number": number, "accept": accept})
}

func (l *Tailnet) NewConversation(computer, token string) error {
	return l.call(computer, token, "/new", map[string]any{})
}

func (l *Tailnet) call(computer, token, path string, body map[string]any) error {
	ctx, cancel := context.WithTimeout(l.ctx, silence)
	defer cancel()
	response, err := l.post(ctx, computer, token, path, body)
	if err != nil {
		return err
	}
	return response.Body.Close()
}

func (l *Tailnet) post(ctx context.Context, computer, token, path string, body map[string]any) (*http.Response, error) {
	address, err := l.address(computer)
	if err != nil {
		return nil, err
	}
	data, err := json.Marshal(body)
	if err != nil {
		return nil, err
	}
	request, err := http.NewRequestWithContext(ctx, "POST", "http://"+address+path, bytes.NewReader(data))
	if err != nil {
		return nil, err
	}
	request.Header.Set("Authorization", "Bearer "+token)
	client := http.Client{
		Transport:     &http.Transport{DialContext: l.server.Dial, DisableKeepAlives: true},
		CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse },
	}
	response, err := client.Do(request)
	if err != nil {
		return nil, errUnreachable
	}
	if response.StatusCode == http.StatusOK {
		return response, nil
	}
	defer response.Body.Close()
	switch response.StatusCode {
	case http.StatusUnauthorized:
		return nil, errToken
	case http.StatusConflict:
		return nil, errBusy
	}
	var refusal struct{ Error string }
	json.NewDecoder(io.LimitReader(response.Body, 64<<10)).Decode(&refusal)
	return nil, fmt.Errorf("%d %s", response.StatusCode, refusal.Error)
}

// address only ever gives a device of the tailnet: tsnet would send anything else outside of it, unencrypted.
func (l *Tailnet) address(computer string) (string, error) {
	peers, err := l.peers()
	if err != nil {
		return "", err
	}
	for _, p := range peers {
		if shortName(p) == computer && len(p.TailscaleIPs) > 0 {
			return net.JoinHostPort(p.TailscaleIPs[0].String(), port), nil
		}
	}
	return "", errUnreachable
}

func (l *Tailnet) peers() ([]*ipnstate.PeerStatus, error) {
	client, err := l.server.LocalClient()
	if err != nil {
		return nil, err
	}
	ctx, cancel := context.WithTimeout(l.ctx, 10*time.Second)
	defer cancel()
	status, err := client.Status(ctx)
	if err != nil {
		return nil, err
	}
	peers := make([]*ipnstate.PeerStatus, 0, len(status.Peer))
	for _, p := range status.Peer {
		peers = append(peers, p)
	}
	return peers, nil
}

func shortName(p *ipnstate.PeerStatus) string {
	name, _, _ := strings.Cut(p.DNSName, ".")
	return name
}

func parseInterfaces(text string) ([]netmon.Interface, error) {
	var list []netmon.Interface
	for line := range strings.Lines(text) {
		f := strings.Fields(line)
		if len(f) < 4 {
			return nil, fmt.Errorf("bad interface line %q", line)
		}
		index, err1 := strconv.Atoi(f[1])
		mtu, err2 := strconv.Atoi(f[2])
		flags, err3 := strconv.Atoi(f[3])
		if err := errors.Join(err1, err2, err3); err != nil {
			return nil, err
		}
		addresses := []net.Addr{} // not nil, or netmon asks Android itself
		for _, a := range f[4:] {
			prefix, err := netip.ParsePrefix(a)
			if err != nil {
				return nil, err
			}
			addresses = append(addresses, &net.IPNet{IP: prefix.Addr().AsSlice(), Mask: net.CIDRMask(prefix.Bits(), prefix.Addr().BitLen())})
		}
		list = append(list, netmon.Interface{
			Interface: &net.Interface{Name: f[0], Index: index, MTU: mtu, Flags: net.Flags(flags)},
			AltAddrs:  addresses,
		})
	}
	return list, nil
}
