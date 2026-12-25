# Bluetooth protocol — ARA pendant ↔ companion app

**Version 1, draft (2026-12-25). Nothing here is implemented or measured.**

[DESIGN.md](DESIGN.md) says what the pendant does. This file gives the byte
layouts, the message order and the timeouts, so that the firmware and the
app can be written separately and still work together. What this file adds
to DESIGN.md is listed under [Decisions taken here](#decisions-taken-here).

## Conventions

- The pendant ("device") is the peripheral and GATT server. The phone is
  the central and GATT client.
- All integers are little endian. `u8`, `u16`, `u32` are unsigned, `i16` is
  signed.
- Reserved bits and bytes are sent as 0 and ignored on receipt.
- An unknown opcode is ignored. Extra bytes at the end of a known message
  are ignored. A message shorter than its layout is ignored.
- A *frame* is one audio packet, 30 ms of sound. An *exchange* is one
  capture and the answer to it.

## Service and characteristics

| Name           | UUID                                   | Properties              | Content                      |
| -------------- | -------------------------------------- | ----------------------- | ---------------------------- |
| ARA service    | `4e1ec20e-8eaa-4db8-b745-9da31e6f5232` | —                       | —                            |
| **audio up**   | `4e1ec20f-8eaa-4db8-b745-9da31e6f5232` | Notify                  | microphone frames            |
| **audio down** | `4e1ec210-8eaa-4db8-b745-9da31e6f5232` | Write Without Response  | reply frames                 |
| **control**    | `4e1ec211-8eaa-4db8-b745-9da31e6f5232` | Write, Notify           | [messages](#control-messages) |
| **status**     | `4e1ec212-8eaa-4db8-b745-9da31e6f5232` | Read, Notify            | [state](#status)             |

The firmware version is read from the standard Device Information Service
(`0x180A`, Firmware Revision String `0x2A26`).

**Security.** Every characteristic above, and every notification
subscription, requires an encrypted link authenticated by LE Secure
Connections with numeric comparison. An unpaired phone can discover the
service but cannot read, write or subscribe.

**One phone at a time.** The device keeps one bond. With no bond it accepts
pairing. With a bond it only accepts connections from that phone. *Erase
all* on the device removes the bond, and works without the old phone.

## Connection

1. A short press on Power/Connect starts connectable advertising: service
   UUID in the advertising data, name `ARA` in the scan response. It stops
   after 30 s.
2. The phone connects. The first time, both screens show the same 6-digit
   code and the user confirms on both.
3. The phone requests an ATT MTU of at least 247. The device requests Data
   Length Extension (251 B) and the 2M PHY; 1M is accepted.
4. The phone subscribes to audio up, control and status.
5. The phone sends `PHONE_HELLO`. The device answers `DEVICE_HELLO`.
6. The device sends one `SETTING` per setting.
7. The phone sends `SET_TIME`, then one `AGENT` per agent. The link is
   ready.

The device disconnects if no `PHONE_HELLO` arrives within 10 s of the link
being encrypted.

**Version.** `PHONE_HELLO` gives the range of versions the app speaks. The
device answers with the highest version it shares with that range, or 0 if
there is none. After a 0, it shows an error and disconnects. The app then
tells the user which side to update. Firmware update uses a
[separate service](#firmware-update) and stays possible: the device waits
for 10 s before disconnecting, and stays connected if an update starts.

**Audio needs both MTU ≥ 247 and Data Length Extension.** Without them the
device stays connected but refuses captures, shows an error and sends
`DEVICE_ERROR`. The app sends no text message (reminder, reply, approval)
below that MTU.

### Connection interval

| When                                                       | Interval | Peripheral latency | Supervision timeout |
| ---------------------------------------------------------- | -------- | ------------------ | ------------------- |
| Idle                                                       | 240 ms   | 0                  | 6 s                 |
| From the button press until the exchange ends              | 15 ms    | 0                  | 6 s                 |
| Whole hands-free session                                   | 15 ms    | 0                  | 6 s                 |

The device requests the change; the phone has the last word. The app also
calls `requestConnectionPriority(HIGH)` on `CAPTURE_START` and goes back to
`BALANCED` when the exchange ends.

**Why the idle interval is 240 ms and not longer.** A new interval only
takes effect at least 6 connection events after the phone accepts it, at the
old interval. Counting about 9 events in all, the switch takes 2.2 s at
240 ms, which fits in the device's 3 s capture buffer. At 500 ms it would
take 4.5 s and could lose speech.

## Order of messages

The protocol relies on two properties of a single ATT bearer: notifications
arrive in the order they were sent, and so do writes. Enhanced ATT, which
opens several bearers, is not used.

- **Firmware:** audio up and control notifications go through one queue.
- **App:** audio down and control writes go through one queue. Android
  allows one GATT operation at a time: wait for `onCharacteristicWrite`
  before the next one, including for Write Without Response.

So `CAPTURE_STOP` always follows the last microphone frame, and
`REPLY_START` always precedes the first reply frame.

## Audio frames

The same format goes in both directions: 16 kHz, mono, 16 bit, IMA ADPCM at
4 bits per sample.

| Offset | Type | Field       | Meaning                                                        |
| ------ | ---- | ----------- | -------------------------------------------------------------- |
| 0      | u8   | sequence    | 0 for the first frame of a stream, then +1, wraps after 255     |
| 1      | i16  | predictor   | decoder state before the first sample of this frame            |
| 3      | u8   | step index  | same, 0 to 88. A frame with a higher value is dropped          |
| 4      | —    | samples     | 1 to 240 B, two samples per byte, **low nibble first**          |

- A full frame is 244 B: 240 B of samples = 480 samples = 30 ms.
- The predictor is a state, not a sample: it is not played.
- Only the last frame of a stream may be shorter. An odd last sample is
  padded with a 0 nibble.
- A new stream starts with predictor 0 and step index 0.
- **Missing frame:** each skipped sequence number is replaced by 480 samples
  of silence. The next frame decodes on its own.

### Decoder

```
step = STEP[index]
diff = step >> 3
if nibble & 4: diff += step
if nibble & 2: diff += step >> 1
if nibble & 1: diff += step >> 2
predictor = clamp(predictor - diff if nibble & 8 else predictor + diff, -32768, 32767)
index = clamp(index + INDEX[nibble & 7], 0, 88)
output predictor
```

`INDEX` = −1, −1, −1, −1, 2, 4, 6, 8

`STEP` =

```
7 8 9 10 11 12 13 14 16 17 19 21 23 25 28 31 34 37 41 45 50 55 60 66 73 80
88 97 107 118 130 143 157 173 190 209 230 253 279 307 337 371 408 449 494
544 598 658 724 796 876 963 1060 1166 1282 1411 1552 1707 1878 2066 2272
2499 2749 3024 3327 3660 4026 4428 4871 5358 5894 6484 7132 7845 8630 9493
10442 11487 12635 13899 15289 16818 18500 20350 22385 24623 27086 29794
32767
```

### Test vectors

Computed with the decoder above.

| Frame (hex)               | Decoded samples                          |
| ------------------------- | ---------------------------------------- |
| `00 00 00 00 70 77 77 fe` | 0, 11, 41, 104, 240, 533, −14, −1134     |
| `05 18 fc 28 70 8f`       | −958, −384, −1617, −1793                 |

## Control messages

Byte 0 is the opcode. Sizes include it. `id` is the
[exchange id](#exchanges).

### Device → phone (notifications)

| Opcode | Name               | Size | Fields after the opcode                                           |
| ------ | ------------------ | ---- | ----------------------------------------------------------------- |
| `0x01` | `DEVICE_HELLO`     | 4    | u8 version (0 = none in common), u8 codec, u8 reply buffer in frames |
| `0x02` | `CAPTURE_START`    | 3    | u8 id, u8 mode: 0 talk, 1 memo, 2 hands-free                      |
| `0x03` | `CAPTURE_STOP`     | 5    | u8 id, u8 reason, u16 frames sent                                 |
| `0x04` | `ABORT`            | 2    | u8 id                                                             |
| `0x05` | `CREDIT`           | 4    | u8 id, u16 total frames allowed since `REPLY_START`               |
| `0x06` | `PLAYBACK_DONE`    | 2    | u8 id                                                             |
| `0x07` | `HANDS_FREE_STATE` | 2    | u8: 0 off, 1 on                                                   |
| `0x08` | `ERASE_NOTICE`     | 1    | —                                                                 |
| `0x09` | `DEVICE_ERROR`     | 2    | u8: 1 MTU too small, 2 no Data Length Extension                   |
| `0x0A` | `SETTING`          | 2–26 | u8 setting, value in effect (see [Settings](#settings))           |
| `0x0B` | `APPROVAL_ANSWER`  | 4    | u8 id, u8 request number, u8: 0 refused, 1 accepted once          |
| `0x0C` | `AGENT_SELECT`     | 2    | u8 agent number                                                   |

`CAPTURE_STOP` reasons: 0 ended by the user, 1 maximum duration reached,
2 `CAPTURE_END_REQUEST` received, 3 capture buffer full (the link was too
slow; what was sent is valid).

### Phone → device (writes with response)

| Opcode | Name                  | Size    | Fields after the opcode                                        |
| ------ | --------------------- | ------- | -------------------------------------------------------------- |
| `0x81` | `PHONE_HELLO`         | 4       | u8 lowest version, u8 highest version, u8 codecs (bit *n* = codec *n*) |
| `0x82` | `SET_TIME`            | 7       | u32 seconds since 1970-01-01 UTC, i16 local offset in minutes  |
| `0x83` | `CAPTURE_END_REQUEST` | 2       | u8 id                                                          |
| `0x84` | `WORKING`             | 2       | u8 id                                                          |
| `0x85` | `REPLY_START`         | 2       | u8 id                                                          |
| `0x86` | `REPLY_END`           | 4       | u8 id, u16 frames sent                                         |
| `0x87` | `REPLY_NONE`          | 2       | u8 id                                                          |
| `0x88` | `PHONE_ERROR`         | 3       | u8 id, u8 code                                                 |
| `0x89` | `HANDS_FREE_END`      | 1       | —                                                              |
| `0x8A` | `REMINDER`            | 2–201   | UTF-8 text, 1 to 200 B                                         |
| `0x8B` | `ERASE_ACK`           | 1       | —                                                              |
| `0x8C` | `SET_SETTING`         | 2–26    | u8 setting, new value                                          |
| `0x8D` | `REPLY_TEXT`          | 4–203   | u8 id, u8 flags (bit 0 = last part), UTF-8 text, 1 to 200 B    |
| `0x8E` | `APPROVAL_REQUEST`    | 5–204   | u8 id, u8 request number, u8 flags (bit 0 = text cut), UTF-8 text, 1 to 200 B |
| `0x8F` | `APPROVAL_CLOSED`     | 3       | u8 id, u8 request number                                       |
| `0x90` | `AGENT`               | 5–28    | u8 agent number, u8 number of agents, u8 active (0 or 1), UTF-8 name, 1 to 24 B |

Text is never cut in the middle of a character. The device replaces a
character missing from its font with a box.

`PHONE_ERROR` codes: 1 transcription failed, 2 agent unreachable, 3 access
token refused, 4 speech synthesis failed, 5 memo could not be
saved, 6 the agent stopped with an
error. The device shows a generic error for a code it
does not know.

**Codecs:** 0 = IMA ADPCM, required on both sides. 1 = reserved for Opus.
The device picks one in `DEVICE_HELLO` and it applies in both directions
until disconnection.

**Time.** The app sends `SET_TIME` at each connection, and again when the
phone's clock, time zone or daylight saving changes. A change that happens
while disconnected shows on the device at the next connection.

**Reminder.** The app only sends one while the status state is idle, and
holds it otherwise. The device may drop one received in another state.

## Exchanges

The device numbers each capture with an `id` from 1 to 255, +1 each time,
then back to 1. Id 0 means "no exchange" and is only used for
[background work](#long-tasks). Every message about that exchange carries it. One exchange is open at
a time, from `CAPTURE_START` until one of these:

- `PLAYBACK_DONE`, after a spoken or written reply;
- `REPLY_NONE`, when there is nothing to play;
- `PHONE_ERROR`;
- `ABORT`;
- a timeout on the device, or the link dropping.

**The device ignores any message whose id is not the open exchange**, and
drops reply frames unless it has received `REPLY_START` for the open
exchange. Whatever was in flight when the user pressed Stop is therefore
discarded without being played.

### Talk

```mermaid
sequenceDiagram
    participant D as Pendant
    participant P as Phone
    Note over D: Talk pressed: record locally, ask for the 15 ms interval
    Note over D: still held at 300 ms
    D->>P: CAPTURE_START (id 7, talk)
    D-->>P: microphone frames, from the press
    Note over D: Talk released
    D->>P: CAPTURE_STOP (id 7, user, 166 frames)
    P->>D: WORKING (id 7), every 10 s
    P->>D: REPLY_START (id 7)
    D->>P: CREDIT (id 7, 66)
    P-->>D: reply frames
    D->>P: CREDIT (id 7, 74), then more as it plays
    P->>D: REPLY_END (id 7, 300 frames)
    Note over D: buffer played to the end
    D->>P: PLAYBACK_DONE (id 7)
```

- Nothing is sent for a press shorter than 300 ms, so a double press never
  opens a talk exchange by mistake. No audio is lost by waiting: it is
  already in the capture buffer.
- Maximum 30 s, then `CAPTURE_STOP` with reason 1.
- An empty transcript gives `REPLY_NONE`.

### Memo

A second press on Talk within 300 ms of the end of a first short press
sends `CAPTURE_START` with mode 1. Recording starts at that second press.
One press on Talk, or Stop, sends `CAPTURE_STOP` with reason 0. Maximum
10 min = 20,000 frames.

The app answers `REPLY_NONE` once the **audio** is saved, without waiting
for the transcription, which can take long. The device is then free again.
If the audio could not be saved it answers `PHONE_ERROR` 5. If the link
drops, the app keeps what it received.

### Hands-free

```mermaid
sequenceDiagram
    participant D as Pendant
    participant P as Phone
    D->>P: HANDS_FREE_STATE (on)
    loop each turn
        D->>P: CAPTURE_START (id n, hands-free)
        D-->>P: microphone frames
        Note over P: end of speech detected
        P->>D: CAPTURE_END_REQUEST (id n)
        D->>P: CAPTURE_STOP (id n, reason 2)
        Note over D,P: reply, as for Talk
        D->>P: PLAYBACK_DONE (id n)
    end
    Note over P: 20 s without speech
    P->>D: HANDS_FREE_END
    D->>P: ABORT (id of the open exchange)
    D->>P: HANDS_FREE_STATE (off)
```

- After `PLAYBACK_DONE` or `REPLY_NONE`, the device opens the next capture.
- The phone counts 30 s from the start of speech, then sends
  `CAPTURE_END_REQUEST`. It counts the 20 s of silence from
  `CAPTURE_START`.
- The device stops a capture by itself after 55 s (20 s + 30 s + 5 s of
  margin) with reason 1.
- The session ends on Power/Connect, Stop, `HANDS_FREE_END`, an error or a
  timeout. In every case the device sends `ABORT` if an exchange is open,
  then `HANDS_FREE_STATE` off.

### Stop

```mermaid
sequenceDiagram
    participant D as Pendant
    participant P as Phone
    P-->>D: reply frames
    Note over D: Stop pressed: silence at once, buffers dropped
    D->>P: ABORT (id 7)
    P-->>D: frames already in flight (dropped)
    Note over P: synthesis cancelled, queue emptied
    Note over D: next capture uses id 8
```

Stop sends `ABORT` during Listening, Thinking and Speaking. The app cancels
everything for that id and sends nothing more for it. A memo is the
exception: Stop ends it and keeps it.

**Mute** (long press on Stop) first acts as Stop, then sets the muted flag.
While muted, no capture starts.

### Written reply

In silent mode the app sends `REPLY_TEXT` parts instead of `REPLY_START`,
frames and `REPLY_END`. The device joins them in order, 2,000 B at most. On
the last part it sends `PLAYBACK_DONE`, which closes the exchange; the text
stays on screen until the user closes it or starts something else. The app
shortens longer answers and keeps the full text.

### Approval

The agent wants to change a file or run a command.

```mermaid
sequenceDiagram
    participant D as Pendant
    participant P as Phone
    P->>D: APPROVAL_REQUEST (id 7, request 1, "Run: npm test")
    Note over D: shown with "Refuse" selected
    alt answered on the pendant
        D->>P: APPROVAL_ANSWER (id 7, request 1, accepted once)
    else answered in the app, or cancelled by the agent
        P->>D: APPROVAL_CLOSED (id 7, request 1)
    end
```

- One request at a time. The app numbers them, and ignores an answer whose
  numbers do not match the open request.
- **Talk switches between "Refuse" and "Accept", Power/Connect validates.**
  Stop refuses and aborts the exchange; for id 0 it only refuses.
- The text is the action itself, as given by the agent, not a summary. If it
  does not fit in 200 B, bit 0 is set, the device only offers "Refuse", and
  the action can be accepted in the app.
- No answer after 60 s: the device sends a refusal. The app also refuses by
  itself after 65 s, or if the link drops.
- The app does not send one while a reply is playing.

### Long tasks

If the agent has not answered after 2 min, the app sends a short reply
("still working") and the exchange ends normally. The work goes on in the
background:

- the app sends `WORKING` with id 0 every 60 s, which only restarts the
  device's inactivity timer;
- an `APPROVAL_REQUEST` uses id 0, and is only sent while the state is idle;
- the result arrives as a `REMINDER`, or as a phone notification if the
  device is not connected.

### Credits

- The device sends the first `CREDIT` right after `REPLY_START`: its whole
  buffer, 66 frames (1.98 s, 16.1 kB).
- The value is a **running total**, not an increment: frames played or
  skipped so far + buffer size. A repeated `CREDIT` changes nothing.
- The device sends a new one each time at least 8 frames have been freed.
- The phone never sends more frames than the latest total. The device drops
  any frame beyond it.
- The total is a u16, so one reply is at most 65,535 frames (32 min).

**Playback** starts at 5 buffered frames, or at `REPLY_END` if there are
fewer. If the buffer runs empty before `REPLY_END`, the device plays silence
and waits. The sequence number keeps counting across sentences: a reply is
one stream.

## Settings

The device stores the settings and is the only reference.

- The app changes one with `SET_SETTING`, while the state is idle.
- The device answers with `SETTING` and the value in effect. If the new
  value is invalid, that is the old one.
- A change made in the device's menu also sends `SETTING`.
- An unknown setting number is ignored.

| Number | Setting                 | Value                                     | Default |
| ------ | ----------------------- | ----------------------------------------- | ------- |
| 1      | voice volume            | u8, 0 to 10                               | 6       |
| 2      | confirmation beeps      | u8, 0 or 1                                | 1       |
| 3      | silent mode             | u8, 0 or 1                                | 0       |
| 4      | reminder sound          | u8, 0 or 1                                | 1       |
| 5      | pet's name              | UTF-8, 0 to 24 B                          | empty   |
| 6      | menu language           | u8: 0 English, 1 French                   | 0       |
| 7      | automatic disconnection | u8, minutes: 2, 5, 10 or 30               | 5       |
| 8      | hands-free allowed      | u8, 0 or 1                                | 1       |
| 9      | memo allowed            | u8, 0 or 1                                | 1       |
| 10     | mic muted at power-on   | u8, 0 or 1                                | 0       |

At first pairing the app sets the language from the phone's.

## Agents

The app sends one `AGENT` message per agent set up by the user, numbered
from 0. It sends the whole list again whenever it changes. The device keeps
it until disconnection.

The user can pick another agent in the device's menu: the device sends
`AGENT_SELECT`, and the app answers with the updated list. The device shows
the agent marked active in that list, never the one it only asked for.

## Timeouts

| What                                                         | Value  | On expiry                                      |
| ------------------------------------------------------------ | ------ | ---------------------------------------------- |
| Advertising                                                  | 30 s   | back to Standby                                |
| No `PHONE_HELLO` after encryption                            | 10 s   | device disconnects                             |
| Exchange open, capture finished, nothing received, nothing left to play | 30 s | device sends `ABORT` and shows an error |
| `WORKING` while the app has no frame to send                 | every 10 s | —                                          |
| App waiting for the agent                                    | 2 min  | "still working", see [Long tasks](#long-tasks) |
| `APPROVAL_REQUEST` without an answer                         | 60 s   | device sends a refusal                         |
| `ERASE_ACK`                                                  | 2 s    | device erases anyway                           |
| Session inactivity                                           | 5 min, [setting 7](#settings) | device disconnects      |

The 30 s timer restarts on every message or frame for the open exchange, and
is stopped while an approval is on screen.
`WORKING` is also sent between two sentences if synthesis is slow.

If the link drops, the exchange is over on both sides and is never resumed.

## Status

| Offset | Type | Field   | Meaning                                                                             |
| ------ | ---- | ------- | ----------------------------------------------------------------------------------- |
| 0      | u8   | battery | 0–100 %, 255 = unknown                                                              |
| 1      | u8   | flags   | bit 0 charging, bit 1 muted, bit 2 hands-free                                       |
| 2      | u8   | state   | 0 idle, 1 listening, 2 memo, 3 thinking, 4 speaking, 5 error, 6 in the menu, 7 waiting for an approval |

The device notifies when any field changes. The app reads it once after
connecting. It is for display and for holding reminders: the exchange itself
only follows control messages.

## Erase all

1. The user confirms on the device, from the menu.
2. If the phone is connected, the device sends `ERASE_NOTICE` and waits up
   to 2 s for `ERASE_ACK`.
3. The device disconnects, erases its bond and settings, and restarts.
4. The app asks for its own confirmation before deleting memos, transcripts,
   settings and the agent's token.

If there was no phone or no `ERASE_ACK`, the screen says that only the
device was erased. The phone cannot trigger an erase.

## Firmware update

Proposal: Zephyr's MCUmgr protocol (SMP) over its own service, with MCUboot
checking the signature of each image, rather than a home-made transfer.

| Name               | UUID                                   |
| ------------------ | -------------------------------------- |
| SMP service        | `8D53DC1D-1DB7-4CD3-868B-8A527460AA84` |
| SMP characteristic | `DA2E7828-FBCE-4E01-AE9E-261174997C48` |

It requires the same authenticated link as the ARA service. No exchange can
start during an update.

## Acceptance checklist

To run on each side against a simulated peer, before real hardware:

- [ ] Both test vectors decode to the exact values.
- [ ] A stream longer than 256 frames: the sequence wraps without silence.
- [ ] One missing frame gives exactly 480 samples of silence.
- [ ] A short last frame, and a reply of fewer than 5 frames, are played.
- [ ] Credits run out: the phone stops, then resumes on the next `CREDIT`.
- [ ] Stop in the middle of a reply: frames and messages of the old id are
      ignored, and the next exchange works.
- [ ] A press under 300 ms sends nothing.
- [ ] Unknown opcode, message too short, message with extra bytes.
- [ ] No common version: error shown, then disconnection.
- [ ] MTU of 23: `DEVICE_ERROR`, no capture.
- [ ] No answer for 30 s: `ABORT`, and the device is usable again.
- [ ] Link lost during a talk, a memo and a reply.
- [ ] Hands-free: 20 s of silence ends the session.
- [ ] Approval: accept, refuse, 60 s without an answer, Stop, link lost, late
      answer, text cut. Only an explicit accept lets the action run.
- [ ] A setting with an invalid value keeps the old one.
- [ ] A 2,000 B written reply is shown in full, accents included.

## Decisions taken here

Accepted by Lord on 2026-12-25, not in DESIGN.md before:

1. One bonded phone at a time. Changing phone means *Erase all*.
2. Idle interval of 240 ms, derived from the 3 s capture buffer. The
   idle current it costs is not measured. The 9 events are an estimate:
   measure the real switch time on an Android phone.
3. `WORKING` every 10 s with a 30 s timeout, and 2 min at most for the
   agent. What happens after 2 min changed the same day: see
   [Long tasks](#long-tasks).
4. Session inactivity of 5 min, and Talk limited to 30 s.
5. Clock set by the phone.
6. A memo is confirmed once saved, before its transcription.
7. MCUmgr / MCUboot for firmware updates.
