# Air-mes Remote Agent

- [Air-mes Remote Agent](#air-mes-remote-agent)
  - [Interface](#interface)
  - [Architecture (decided)](#architecture-decided)
  - [Hardware — fixed BOM](#hardware--fixed-bom)
  - [Repository layout](#repository-layout)
  - [Open / not yet validated](#open--not-yet-validated)
  - [Licence](#licence)

A standalone physical device for talking to an AI agent without touching a PC or a phone: Claude Code by default, or Codex, Mistral Vibe or Hermes.
Form factor target: a rectangular pendant, no fixed wearing mechanism — pocket or necklace, whoever wears it decides.
> Screen + 4 physical buttons coming soon.

The project is a free DIY build.

**Status: design phase, hardware ahead of firmware.**
No code exists yet on the device or in the companion app. A first version of the bridge to Claude Code works from the terminal.
The KiCad rev 2.1 schematic and four-layer board use the nRF52840. The SolidCraft case v0.2 follows that board.
`docs/DESIGN.md` is the source of truth for every decision below; this file only summarises it.

## Interface

The e-paper screen will show the menu and a small virtual pet (Tamagotchi / Flipper Zero style).

- **Power/Connect** — short press: connect over BLE; once connected, start or end hands-free conversation. Long press: power on/off. In menu: confirm.
- **Talk** — push-to-talk: hold to talk, release to stop. Double press: start a voice memo; one press ends it. In menu: down.
- **Stop** — short press: stop everything (a memo in progress is kept). Long press: mute/unmute the mic. In menu: up.
- **Menu** — short press: open settings, including Erase all. Long press: back.

## Architecture (decided)

The device is a BLE audio terminal; speech recognition and synthesis run on the phone.

1. While Talk is held, the device streams microphone audio (16 kHz, IMA ADPCM, 64 kbit/s) over BLE to a relay: the companion app on Lord's Android phone, not a fixed hub — it has to travel with him for the "real remote access" requirement below.
2. The app transcribes it on the phone (Whistle) and forwards the text to the agent on the user's computer, by default over an embedded Tailscale/Headscale tunnel (`tsnet`); direct connection and plain LAN are user-selectable alternatives, not hard-wired to Lord's own setup.
3. The reply text comes back the same way; the app synthesises it on the phone (Babylon.cpp/Kokoro) and streams the audio back over BLE.
4. The device plays it through its amplifier and speaker.

The speech engines are a setting in the app, with no automatic cloud fallback.

Topology: `device --BLE audio--> companion app --text over tsnet/direct/LAN--> bridge on the PC --> agent`.
The agent can read freely; changing a file or running a command must be accepted on the pendant.
No direct device-to-PC BLE link.
Intended use: real remote access, not just the local network.

The device has no built-in knowledge of the agents or of any speech engine — the companion app manages connectivity, configuration and firmware updates over BLE. Device firmware will use Zephyr / nRF Connect SDK. A blank module needs a one-time SWD flash.

## Hardware — fixed BOM

Selected parts for the build. See the [parts and tools reference](models/pcb/BOM_to_buy.md).

| Part       | Ref                                                | Brand                                 |
| ---------- | -------------------------------------------------- | ------------------------------------- |
| MCU        | `MDBT50Q-1MV2` (Nordic nRF52840, chip antenna) | Raytac |
| Display    | `GDEY0213B74` — 2.13", 250 × 122 e-paper, SSD1680 (measured 59.22 × 29.21 × 1.08 mm) | Good Display |
| Microphone | `T5838` (`MMICT5838-00-012`, PDM MEMS) | TDK InvenSense |
| Speaker    | `CDS-20144` (1 W, 4 Ω) | Same Sky (formerly CUI Devices) |
| Battery    | `LP702030` 350 mAh Li-Po, JST-PH (measured 30.6 × 19.46 × 6.95 mm) | EEMB |
| Charge IC  | `TP4056` | TPOWER |
| Fuel gauge | `MAX17048G+T10` | Analog Devices / Maxim Integrated |
| Amplifier  | `MAX98357A` | Analog Devices / Maxim Integrated |
| USB-C      | `TYPE-C 16PIN 2MD(073)`, 16-pin | SHOU HAN |

## Repository layout

- `firmware/` — the pendant's OS (Zephyr / nRF Connect SDK), no code yet.
- `app/` — the Android companion app. First version: typed questions and approvals, no voice or pendant yet.
- `bridge/` — program for the computer that links the app to the agent. First version, Claude Code only.
- `docs/DESIGN.md` — full decision log: Bluetooth, form factor, MCU, audio, enclosure, companion app, agents, device settings, licence, UX state machine, charging/serviceability, BOM.
- `docs/protocol.md` — Bluetooth protocol between the pendant and the app (draft).
- `docs/build_tracklist_template.md` — build checklist for DIY builders.
- `models/case/` — parametric SolidCraft shell, see `models/case/README.md`.
- `models/pcb/` — KiCad schematic and routed nRF52840 rev 2.1 board, see `models/pcb/README.md`.
- `models/pcb/BOM_to_buy.md` — parts and tools reference.

## Open / not yet validated

- **Antenna clearance** — check the rev 2.1 keep-out against Raytac and Nordic guidance and range-test the prototype in its case. The historical ESP32-S3 clearance of ~13.8 mm was assessed against Espressif's 15 mm guidance.
- **Case bosses** — case v0.2 has bosses for M2 × 3 mm brass heat-set inserts and uses M2 × 8 mm Phillips or Pozidriv screws. Fit is untested.
- **E-Ink screen mounting**: FPC ribbon routing, bend radius and a non-damaging retention method aren't finalised; the current shell isn't sealed against water/dust.
- **Battery/screen access** — verify that the split shell gives access to both parts after removing the two screws.
- **Firmware and companion app**: neither has a single line of code yet. BLE audio throughput against a real Android phone, Whistle's and Kokoro's speed on the phone, and French through Babylon.cpp are not measured.
- UX timeouts (connect ~30 s, session inactivity, max Talk hold ~30-60 s) are starting values, expected to move once there's a real device to test against.

## Licence

Multi-licence, same pattern as Wizards Towers/turbofat. Each folder has its own `LICENSE` file, listed in [LICENSE.md](LICENSE.md). Rationale: the *Licence* section of `docs/DESIGN.md`.

- **Device firmware: MIT.**
- **Bridge: MIT.**
- **Companion app (Android): MIT** — links Whistle (Apache-2.0) and Babylon.cpp (MIT), cited in a `NOTICE` file.
- **Lord's own 3D models (shells): CC-BY-SA**, matching the "people remix it" intent. Same for the documentation.
- **Circuit board: CERN-OHL-S-2.0.**
