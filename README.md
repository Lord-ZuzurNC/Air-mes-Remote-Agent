# Air-mes Remote Agent

- [Air-mes Remote Agent](#air-mes-remote-agent)
  - [Interface](#interface)
  - [Architecture (decided)](#architecture-decided)
  - [Hardware — fixed BOM](#hardware--fixed-bom)
  - [Repository layout](#repository-layout)
  - [Open / not yet validated](#open--not-yet-validated)
  - [Licence](#licence)

A standalone physical device for talking to Hermes without touching a PC or a phone.
Form factor target: a rectangular pendant, no fixed wearing mechanism — pocket or necklace, whoever wears it decides.
> Screen + 4 physical buttons coming soon.

The project is a free DIY build.

**Status: design phase, hardware ahead of firmware.**
No code exists yet, neither on the device nor in the companion app.
The KiCad rev 1 schematic and four-layer autorouted board use the ESP32-S3. The 2026-12-17 decision switches to the nRF52840. The schematic and PCB redraw is pending, and the SolidCraft case stand-ins still follow rev 1.
`docs/DESIGN.md` is the source of truth for every decision below; this file only summarises it.

## Interface

The e-paper screen will show the menu and a small virtual pet (Tamagotchi / Flipper Zero style).

- **Power/Connect** — short press: connect over BLE. Long press: power on/off. In menu: confirm.
- **Talk** — push-to-talk: hold to talk, release to stop. In menu: down.
- **Stop** — short press: stop everything. Long press: mute/unmute the mic. In menu: up.
- **Menu** — short press: open settings. Long press: back.

## Architecture (decided)

The device is a BLE audio terminal; speech recognition and synthesis run on the phone.

1. While Talk is held, the device streams microphone audio (16 kHz, IMA ADPCM, 64 kbit/s) over BLE to a relay: the companion app on Lord's Android phone, not a fixed hub — it has to travel with him for the "real remote access" requirement below.
2. The app transcribes it on the phone (Whistle) and forwards the text to Hermes/PC, by default over an embedded Tailscale/Headscale tunnel (`tsnet`); direct connection and plain LAN are user-selectable alternatives, not hard-wired to Lord's own setup.
3. The reply text comes back the same way; the app synthesises it on the phone (Babylon.cpp/Kokoro) and streams the audio back over BLE.
4. The device plays it through its amplifier and speaker.

The speech engines are a setting in the app, with no automatic cloud fallback.

Topology: `device --BLE audio--> companion app --text over tsnet/direct/LAN--> PC/Hermes`.
No direct device-to-PC BLE link.
Intended use: real remote access, not just the local network.

The device has no awareness of Hermes or of any speech engine — the companion app manages connectivity, configuration and firmware updates over BLE. Device firmware will use Zephyr / nRF Connect SDK. A blank module needs a one-time SWD flash.

## Hardware — fixed BOM

Selected parts for the build. See the [parts and tools reference](models/pcb/BOM_to_buy.md).

| Part       | Ref                                                | Brand                                 |
| ---------- | -------------------------------------------------- | ------------------------------------- |
| MCU        | `MDBT50Q-1MV2` (Nordic nRF52840, chip antenna, pending PCB redesign) | Raytac |
| Display    | `GDEY0213B74` — 2.13", 250 × 122 e-paper, SSD1680 (measured 59.22 × 29.21 × 1.08 mm) | Good Display |
| Microphone | `T5838` (`MMICT5838-00-012`, PDM MEMS) | TDK InvenSense |
| Speaker    | `CDS-20144` (1 W, 4 Ω) | Same Sky (formerly CUI Devices) |
| Battery    | `LP702030` 350 mAh Li-Po, JST-PH (measured 30.6 × 19.46 × 6.95 mm) | EEMB |
| Charge IC  | `TP4056` | TPOWER |
| Fuel gauge | `MAX17048G+T10` | Analog Devices / Maxim Integrated |
| Amplifier  | `MAX98357A` | Analog Devices / Maxim Integrated |
| USB-C      | `TYPE-C 16PIN 2MD(073)`, 16-pin | SHOU HAN |

## Repository layout

- `docs/DESIGN.md` — full decision log: Bluetooth, form factor, MCU, audio, enclosure, companion app, licence, UX state machine, charging/serviceability, BOM.
- `docs/build_tracklist_template.md` — build checklist for DIY builders.
- `models/case/` — parametric SolidCraft shell, see `models/case/README.md`.
- `models/pcb/` — KiCad schematic and routed ESP32-S3 rev 1 board, see `models/pcb/README.md`.
- `models/pcb/BOM_to_buy.md` — parts and tools reference.

## Open / not yet validated

- **PCB redesign and antenna clearance** — redraw the schematic and PCB for the nRF52840, check the keep-out against Raytac and Nordic guidance, and range-test the prototype in its case. The earlier ~13.8 mm clearance was assessed against Espressif's 15 mm guidance.
- **Case bosses** — resize the current Ø1.7 mm tapping pilots for M2 brass heat-set inserts. Use M2 × 8 mm Phillips or Pozidriv screws.
- **E-Ink screen mounting**: FPC ribbon routing, bend radius and a non-damaging retention method aren't finalised; the current shell isn't sealed against water/dust.
- **Battery/screen access** — verify that the split shell gives access to both parts after removing the two screws.
- **Firmware and companion app**: neither has a single line of code yet. BLE audio throughput against a real Android phone, Whistle's and Kokoro's speed on the phone, and French through Babylon.cpp are not measured.
- UX timeouts (connect ~30 s, session inactivity, max Talk hold ~30-60 s) are starting values, expected to move once there's a real device to test against.

## Licence

Multi-licence, same pattern as Wizards Towers/turbofat. Full rationale: `docs/DESIGN.md#licence--decided-2026-11-09`.

- **Device firmware: not chosen** — it no longer contains a speech engine, so nothing forces a licence on it.
- **Companion app (Android): MIT** — links Whistle (Apache-2.0) and Babylon.cpp (MIT), cited in a `NOTICE` file.
- **Lord's own 3D models (shells): CC-BY-SA**, matching the "people remix it" intent.
