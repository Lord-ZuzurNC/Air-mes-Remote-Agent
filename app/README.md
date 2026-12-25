# ARA companion app

The Android app that links the pendant to the chosen agent. First version: typed questions to the [bridge](../bridge/README.md) on your computer, answers, and approvals. No voice and no pendant yet.

- What it must do: [design](../docs/DESIGN.md)
- How it will talk to the pendant: [Bluetooth protocol](../docs/protocol.md)

## Network

The app joins your Tailscale (or Headscale) network by itself, with Tailscale's `tsnet` library. It does not use Android's VPN slot, so another VPN can stay on, and the Tailscale app is not needed. Tailscale's log upload is turned off.

## Set up

1. On the computer: install Tailscale, sign in, then start the bridge on its Tailscale address:

   ```bash
   ARA_HOST=$(tailscale ip -4) node bridge.js ~/path/to/a/folder
   ```

2. In the app: **Connect**, sign in on the page that opens, choose the computer, and paste the bridge token.

## Build

You need JDK 21, Go 1.27, and the Android SDK with NDK 29.0.14206865. Set `ANDROID_HOME`. If JDK 21 is not your default Java, add `org.gradle.java.installations.paths=/path/to/jdk` to `~/.gradle/gradle.properties`.

```bash
./gradlew assembleDebug
```

The app is then in `build/outputs/apk/debug/`. Android 12 or later. Network tests, with a local tailnet and the real bridge (needs Node):

```bash
cd link && go test ./...
```

`link/` is the network part, in Go; `src/` is the app, in Kotlin.

## Not there yet

- Voice, the pendant, other agents, reminders.
- Work that continues when the app loses its connection, or when Android suspends it in the background: it is cancelled, or its approval is refused.
- The conversation is lost when the app closes.
- A direct connection without Tailscale.

Licence: [MIT](LICENSE). Tailscale is BSD-3-Clause; its dependencies and the future speech engines keep their own licences. They must be credited in a `NOTICE` file before an APK is published.
