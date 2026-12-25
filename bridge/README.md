# ARA bridge

Runs on your computer and links the companion app to an AI agent. First version: Claude Code only. See *Agents* in the [design](../docs/DESIGN.md).

## Try it

You need Node 22 or later, and Claude Code 2.1.327 or later, already signed in.

```bash
npm ci
```

```bash
node bridge.js ~/path/to/a/folder
```

The folder is where Claude works. Then, in another terminal:

```bash
node ask.js "What is in this folder?"
```

`node ask.js --new` starts a new conversation. Tests: `npm test` (they use a fake agent, not your subscription).

## Safety

- Claude reads without asking. Before it changes a file or runs a command, the bridge asks. Only an explicit yes accepts, for that one action. No answer in 65 s is a refusal.
- The bridge puts Claude in its *Manual* mode and does not start if that fails. It stops Claude if that mode changes.
- Your Claude Code settings files are not loaded, so your allow rules cannot skip the question. This also leaves out your `CLAUDE.md` files, hooks and plugins.
- Every request needs the token, created on first start in `~/.config/ara-bridge/token` and readable by you only.
- The bridge has no encryption of its own. It listens on this computer only. To reach it from the phone, set `ARA_HOST` to the computer's Tailscale address, which is encrypted. Do not expose it on the internet or an untrusted network.

Claude uses the account that Claude Code is signed in with. The bridge never reads it. It warns if `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN` is set, since those can be billed instead of your subscription.

| Variable                 | Default               |
| ------------------------ | --------------------- |
| `ARA_HOST`               | `127.0.0.1`           |
| `ARA_PORT`               | `8765`                |
| `CLAUDE_CODE_EXECUTABLE` | `claude` on your PATH |

## API

`POST` with a JSON object and `Authorization: Bearer <token>`.

| Address     | Body                          | Answer                                                          |
| ----------- | ----------------------------- | --------------------------------------------------------------- |
| `/ask`      | `{"text": "…"}`               | events, one JSON object per line, until `answer` or `error`     |
| `/approval` | `{"number": 1, "accept": true}` | `{}`, or 409 if that request is not open                      |
| `/new`      | `{}`                          | `{}`                                                            |

| Event             | Fields                       | Meaning                                       |
| ----------------- | ---------------------------- | --------------------------------------------- |
| `working`         | —                            | every 10 s                                    |
| `approval`        | `number`, `action`, `details` | waiting for `/approval`. `action` is never cut |
| `approval_closed` | `number`, `accepted`         | answered, timed out or cancelled              |
| `answer`          | `text`                       | the end                                       |
| `error`           | `message`                    | the end                                       |

One question at a time: another gets 409. Closing the connection cancels the question.

## Not there yet

- Codex, Mistral Vibe and Hermes.
- Work that continues when the phone loses its connection: for now it is cancelled.
- The conversation is lost when the bridge restarts.

Licence: [MIT](LICENSE). The adapter it installs, `claude-agent-acp`, is Apache-2.0; Claude Code keeps Anthropic's terms.
