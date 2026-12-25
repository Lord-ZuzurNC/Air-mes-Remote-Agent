# ARA — case (bottom shell + screen bezel + button caps) — v0.2

**2026-12-18 (PCB rev 2.1, nRF52840).** The case is 5 mm shorter than
the 90.8 mm v0.1 case. The Raytac MDBT50Q-1MV2 antenna ends flush with
the rev 2.1 board. From v0.1 to v0.2, `ant_l` drops from 6 to 0 mm and
`mod_l` from 25.5 to 19.5 mm. `ant_gap`
grows from 0.6 to 1.6 mm past the PCB's +X edge for the bezel hooks.
For the same board point, new case X = old case X + 2.5 mm. The
stand-ins follow PCB rev 2.1. The Raytac stand-ins use `nrf_cx`,
`nrf_l`, `nrf_w`, `nrf_h` and `nrf_ant`. See the [PCB rev 2.1 layout](../pcb/README.md).

**Heat-set inserts.** The two bezel posts are at X −37.4, Y ±10.5 mm
(Y ±11.5 mm in v0.1). Each Ø6 mm boss runs from z = 3.1 to 7.1 mm.
A Ø3.2 mm hole, 3.6 mm deep, leaves 1.4 mm of radial wall. The design
takes an M2 × 3 mm brass heat-set insert with OD ≈ 3.6 mm, such as the
Ruthex M2×3 class. Check the chosen insert in a print. See
**Assembly and retention** for screw clearance and **Margins** for the
gaps around the bosses.

**Status — geometry built and overlap-checked. Printing and fit tests
are pending.** Rectangular, 85.8 × 33.8 × 12.5 mm assembled, 35.8 mm
across the button caps. Three printable parts (shell, bezel and one cap
shape printed four times) and 23 component ghosts in one SolidCraft
design. The 1 mm clearance check covered all 29 bodies and found zero
overlaps.

The PNG renders below are from v0.2 (2026-12-25); their colours only
separate the parts. The iso view shows the
right long wall with the USB-C opening and two button caps. The back view
shows the speaker grille and the two screws at the bottom end.

![v0.2 iso view](ara_case_iso.png)

![v0.2 back view](ara_case_back.png)

## Files

| File                                    | Content                                                                                         |
| --------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `ara_case.sc`                           | SolidCraft source: parameters, shell, bezel, the four caps (`ButtonCap1`–`4`), all ghosts (`G_*`) |
| `ara_bottom_shell.stl`                  | Bottom shell re-exported for v0.2 (Z up, back face on the bed)                                    |
| `ara_bezel.stl`                         | Bezel re-exported for v0.2 (flip to print front-face down)                                       |
| `ara_button_cap.stl`                    | Button cap from v0.1 (prints as it lies, no support), one shape to print four times               |
| `ara_case_assembly.step`                | All 29 bodies re-exported for v0.2, for import into other CAD                                     |
| `ara_case_iso.png`, `ara_case_back.png` | v0.2 renders (`solidcraft-cli snapshot`)                                                               |

## Axes and orientation words

Model axes: X along the length, Y across the width, Z from the back face
(z = 0) to the front (display side). Origin at the centre of the outline.

| Word                  | Meaning in the model                            | What is there                                          |
| --------------------- | ----------------------------------------------- | ------------------------------------------------------ |
| **top** (end)         | **+X**, the end with the two plastic hooks      | Raytac chip antenna and printed hooks.                              |
| **bottom** (end)      | **−X**, the end with the two screws             | Screws and posts, speaker, mic port, display FPC fold. |
| **back face**         | z = 0                                           | Speaker grille, screw heads.                           |
| **top plate**         | the bezel, +Z                                   | Screen side.                                           |
| left / right          | +Y / −Y, looking at the display with the top up | USB-C is on the right wall.                            |
| horizontal / vertical | along Y / along X                               | Device held in portrait.                               |

The firmware draws the panel in portrait with +X up; the panel's FPC tail
is then at the bottom.

## Stack (Z)

| z (mm)      | Layer                                                                                                                                                  |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 0 → 1.6     | back wall (`floor_t`), speaker grille; locally 0 → 3.0 under the two screws                                                                            |
| 1.6 → 8.55  | battery (6.95); speaker (2.1 → 5.3, on a 0.5 gasket) at the bottom end                                                                                             |
| 3.1 → 7.1   | heat-set insert bosses at the bottom end                                                                                                             |
| 8.55 → 8.9  | gap battery → PCB (`batt_gap` 0.35)                                                                                                                    |
| 8.9 → 9.9   | PCB (`pcb_t` 1.0), every component on its back-facing side; tallest: JST-PH header 3.4 → 8.9, switches 5.6 → 8.9, USB-C 5.74 → 8.9, Raytac module 6.7 → 8.9, inductor L1 5.9 → 8.9 |
| 9.9 → 10.22 | foam pad, compressed (`disp_gap` 0.32)                                                                                                                 |
| 10.22 → 11.3 | display panel (1.08)                                                                                                                                  |
| 11.3 → 12.5 | bezel (`bezel_t` 1.2), flush with the shell rim; its underside bears on the panel border (`top_gap` 0)                                                 |

The PCB rests on a 1.2 mm ledge (`ledge`) running along both long walls at
z = 8.9, interrupted at the four switches and at the USB-C. The bezel drops
into a rabbet in the rim: 1.0 mm outer lip (`lip`), 0.15 mm fit per side
(`bez_fit`).

## Layout (XY)

Length is set by one sum, all named parameters.

`cav_l = fpc_fold 6.0 + disp_l 59.2 + ant_keepout 15.0 + ant_l 0 + ant_gap 1.6 = 81.8`,
`L = cav_l + 2·wall = 85.8`. The width is `W = disp_w 29.2 + 2·fit 0.3 + 2·wall 2.0 = 33.8`.

`fpc_fold = post_clear 1.5 + post_d 4.0 + 0.5 = 6.0` is the strip between
the bottom end wall and the panel. It houses the FPC fold and the two
bezel posts. The PCB coordinate mapping is board = case + (97.5, 100) mm.
The table uses case coordinates.

| Item                            | X range (mm)       | Y range (mm)        | Note                                                                   |
| ------------------------------- | ------------------ | ------------------- | ---------------------------------------------------------------------- |
| PCB                             | −40.65 → 39.3      | ±14.65              | One slot and two post holes                                            |
| Display outline                 | −34.9 → 24.3       | ±14.6               | FPC end at −X                                                          |
| Display active area             | −26.95 → 21.60     | ±11.85              | From the panel drawing, see **Display window**                         |
| Bezel window                    | −27.45 → 22.10     | ±12.35              | Active area + 0.5 mm margin                                            |
| Raytac module body (`G_Module`) | 23.8 → 35.55       | ±5.25               | z 6.7 → 8.9                                                            |
| Raytac antenna (`G_Antenna`)    | 35.55 → 39.3       | ±5.25               | z 6.7 → 8.9, flush with the PCB’s +X edge                              |
| Battery                         | −10.7 → 19.3       | ±9.75               | On the floor, z 1.6 → 8.55                                             |
| Battery lead end (`G_BattPCM`)  | −12.7 → −10.7      | ±9.75               | Allowance, z 1.6 → 5.6                                                 |
| Speaker (`G_Speaker`)           | −35.1 → −21.1      | ±10.0               | 20 × 14 × 3.2 mm, 4 mm corner radii per the Same Sky CDS-20144 drawing |
| USB-C (`G_USB`)                 | −20.72 → −11.78    | −15.9 → −8.55       | Right wall, z 5.74 → 8.9; mouth recessed 1.0 mm                        |
| FPC slot in the PCB             | −37.10 → −34.40    | −6.8 → 7.2          | `fpc_slot` 2.7 × `fpc_slot_w` 14.0, centred on the tail                |
| FPC connector (`G_FPC`)         | −29.2 → −23.6      | −7.35 → 7.75        | Mouth toward the slot, 5.7 mm inboard of the panel end                 |
| JST-PH header J2 (`G_JST`)      | −20.6 → −12.7      | 4.2 → 11.8          | Mouth toward −Y, z 3.4 → 8.9                                           |
| TP4056 (`G_TP4056`)             | −17.9 → −11.9      | −5.67 → −0.77       | z 7.15 → 8.9                                                           |
| MAX98357A (`G_MAX98357A`)       | −29.9 → −26.9      | −12.85 → −9.85      | z 8.15 → 8.9                                                           |
| MAX17048 (`G_MAX17048`)         | −5.1 → −3.1        | 10.8 → 12.8         | z 8.15 → 8.9                                                           |
| AP2112K (`G_AP2112K`)           | 1.2 → 4            | 10.43 → 13.33       | z 7.45 → 8.9                                                           |
| Inductor L1 (`G_L1`)            | −33.47 → −29.47    | 9.51 → 13.51        | z 5.9 → 8.9                                                            |
| Bezel posts / screws            | x = −37.4          | y = ±10.5           | Ø4.0 posts through Ø4.4 PCB holes, Ø6 bosses below the PCB             |
| Bezel hooks                     | At the +X end wall | 6 → 12 on each side | Printed plastic                                                        |
| Buttons                         | Centred at x = ±8  | Both long walls     | 5.2 × 3.6 mm openings, z 5.4 → 9.0; 7.0 mm wide flange pockets         |
| Switches                        | ±5.75 → ±10.25     | ±11.2 → ±14.59      | PCB back side, z 5.6 → 8.9, stem toward the wall                       |
| Mic port                        | x = −38.875        | y = 0               | Ø1.0 through the bezel; Ø3.0 chimney down to 0.5 mm above the PCB      |
| Microphone (`G_Mic`)            | −40.2 → −37.55     | −1.04 → 2.46        | z 7.92 → 8.9                                                           |

**Battery access:** by full split — two screws out, shell off, unplug the
JST-PH from the PCB's back side.

## Rev 1 board update

**Historical — case v0.1 / PCB rev 1.** These stand-in positions preceded
the [rev 2.1 board placement changes](../pcb/README.md#placement-changes-from-rev-1).

| Ghost          | Part                              | New box (x, y, z mm)                              |
| -------------- | --------------------------------- | ------------------------------------------------- |
| `G_USB`        | SHOU HAN 16-pin, LCSC C2765186     | −23.22 → −14.28, −15.90 → −8.55, 5.74 → 8.90      |
| `G_Mic`        | TDK T5838 (MK1, 270°)             | −42.70 → −40.05, −1.04 → 2.46, 7.92 → 8.90        |
| `G_TP4056`     | U2, ESOP-8                        | −20.40 → −14.40, −5.67 → −0.77, 7.15 → 8.90       |
| `G_MAX17048`   | U3, TDFN 2 × 2                    | −13.15 → −11.15, 10.80 → 12.80, 8.15 → 8.90       |
| `G_MAX98357A`  | U4, TQFN 3 × 3                    | −32.40 → −29.40, −12.85 → −9.85, 8.15 → 8.90      |
| `G_AP2112K`    | U5, SOT-23-5                      | 0.25 → 3.05, 10.43 → 13.33, 7.45 → 8.90           |
| `G_L1`         | L1, 4 × 4                         | −37.08 → −33.08, 9.42 → 13.42, 5.90 → 8.90        |

`usb_h` 3.2 → 3.16 and `usb_d` 7.15 → 7.35; the wall opening follows and keeps `usb_clr` 0.35
(9.64 × 3.86 mm). The new small parts (1.8 V regulator, level shifter, crystal, passives) are
≤ 2 mm tall and have no ghost.

Added:

- **Mic chimney** (`MicChimney`, `MicBore`): Ø3.0 (`mic_chim_d`) tube under the bezel at the mic
  port, down to 0.5 mm (`mic_gasket`) above the PCB, Ø1.0 bore. A Ø3 × Ø1.2 ring of closed-cell
  foam or silicone, compressed to 0.5, seals the port to the PCB sound hole. 1.48 mm to the FPC tail.
- **Speaker gasket**: the speaker now sits on a 0.5 mm (`spk_gasket`) compressed ring around the
  grille, z 2.1 → 5.3; 0.6 mm under L1.
- **Locating ribs** on the floor, 0.8 thick × 1.5 tall (`rib_t`, `rib_h`), 0.3 from the part
  (`rib_clr`): battery on both long sides and at the module end (lead end left open), speaker on
  both long sides and at the JST end (0.3 under the JST body).

**Measured parts (2026-12-16, caliper 0.01 mm):**

| Part | Measured (mm) | Model |
| ---- | ------------- | ----- |
| Battery EEMB LP702030, 3.7 V 350 mAh, JST-PH 2-pin lead | 30.60 overall (kapton/PCM end included) × 19.46 × 6.95 | `batt_l` 30 + 2.0 lead-end allowance, `batt_w` 19.5, `batt_h` 6.95 |
| Panel Good Display GDEY0213B74 (label "…B74-C2"), FPC-A002 tail | 59.22 × 29.21 × 1.08 | `disp_l` 59.2, `disp_w` 29.2, `disp_t` 1.08 |

The measurements confirm the panel outline, active area and tail geometry used in the model. The tail's gold contacts are on the panel's front face; after the U-fold down
through the slot and back under the board they face away from the PCB, which is what the
top-contact FH12A wants. Pin 1 is on the +Y side, as modelled. Peel the red tab (protective film)
before assembly.

The stack keeps its height: the thicker panel takes 0.08 mm from the foam (`disp_gap` 0.40 →
0.32) and the thinner battery gives it back (`batt_gap` 0.30 → 0.35). The battery ribs follow
`batt_w`; side play is 0.32 mm per side.

The 0.35 mm battery-to-PCB gap is about 5% of the measured pack thickness.
The pack's allowance for swelling over its life is unvalidated.

**2026-12-25 — screw pads.** The Ø4.2 counterbores were tangent to the
edges of the screw pads, which left four non-manifold edges and no wall
there. A Ø5.8 round (`ScrewPadRoundA`/`B`) now gives 0.8 mm of wall around
each counterbore. The exported shell has no non-manifold edge, and the
clearances under 1 mm between bodies are unchanged, with zero overlaps.

## Display window

Good Display's mechanical drawing of the GDEY0213B74 gives what the model
needed: along the length the active area starts 0.45 + 1.45 + 0.40 + 0.40 =
2.70 mm from the panel's top (non-FPC) end (`act_top`) and stops 7.95 mm
short of the FPC end; across the width it is centred, 2.75 mm per side. The
active area therefore sits 2.625 mm toward the top of the outline
(`act_off_x = disp_l/2 − act_top − act_l/2`), and the window follows it.

In v0.2 the panel ends at X 24.3 mm, 11.25 mm short of the Raytac antenna's
−X edge in plan view. The window ends at X 22.10 mm, 2.20 mm below the
panel's top edge. The bezel has 20.8 mm above the window and 15.45 mm
below it. The window centre is 2.675 mm below the case centre.

## USB-C

The SHOU HAN 16-pin receptacle (LCSC C2765186) is on the right long wall
(−Y), centred at X −16.25 mm, 26.65 mm from the bottom end's outer face.
Its stand-in is 8.94 × 7.35 × 3.16 mm (X × Y × Z). The opening is a
9.64 × 3.86 mm stadium including `usb_clr` 0.35 mm per side, cut through
the wall and ledge. The mouth is recessed 1.0 mm from the outer wall.

The nominal X gap between the USB-C opening and the lower right button
opening is 0.83 mm (from their widths and centres). The minimum wall
thickness between the USB-C opening and the wider flange pocket was not
re-measured.

## Button caps

One shape, printed four times (`ButtonCap1`–`4`, at SW1–SW4). It is
symmetric about both of its mid-planes, so the same part fits either wall
and cannot go in upside down.

| Part of the cap | Size (mm)                    | Where (cap 1, +Y wall, fully out)                     |
| --------------- | ---------------------------- | ----------------------------------------------------- |
| Flange          | 6.6 × 1.21 × 3.1             | x 4.7 → 11.3, y 14.69 → 15.9, z 5.6 → 8.7             |
| Shaft and cap   | 4.8 × 2.0 × 3.1              | y 15.9 → 17.9: 1.0 in the wall, 1.0 proud (`cap_proud`) |
| Whole           | 6.6 × 3.21 × 3.1, 54.52 mm³  |                                                       |

The flange cannot sit inside the cavity as the shell stood: the switch
body fills the opening's inner mouth (4.5 of its 5.2 mm, front face at
y = 13.76 against the ledge face at 13.7), and its actuator tip is at
y = 14.59, 0.31 mm from the wall. The flange is therefore in the wall. The
shell has a pocket at each button (`BtnPocketA`–`D`): the opening is 7.0 mm
wide instead of 5.2 (`cap_wing` 0.9 per side) from the cavity out to
1.0 mm from the outer face (`cap_lip`). The 5.2 × 3.6 opening itself
remains only through that last 1.0 mm. The flange's two 0.9 mm wings stop
against the lip.

Along its travel the cap floats between the lip and the actuator tip:
0.10 mm (`cap_gap`) to the tip when fully out. Sliding clearance is 0.2 mm
per side (`cap_clr`) in the opening and the pocket; in Z it is 0.2 below
and 0.3 above, which keeps the cap 0.2 mm under the PCB plane.

Opening and pocket are as tall as the switch, not as its stem. The body
stands 3.3 mm off the board (z 5.6 → 8.9) and its front face is at
y = 13.76, 0.06 mm past the ledge face: left in place below the opening,
the ledge meets the body. Floor at z = 5.4, 0.2 mm under the body;
ceiling at 9.0, 0.1 mm over the PCB plane (`btn_h = sw_h + 0.3`). The cap
fills that height less its clearance: its back face covers z 5.6 → 8.7,
the stem's 6.2 → 8.2 lies inside it, and its mid-height (7.15) is
0.05 mm from the stem axis (7.2).

Switch figures used: **4.5 × 3.4 × 3.3 mm, operating force 1.6 N, travel
0.2 mm, side push** (Alps Alpine product page for the SKRTLAE010; its
specification gives 1.6 ± 0.5 N and 0.2 +0.2/−0.1 mm). From the
dimension drawing on that page: 3.3 mm is the height above the board,
3.4 mm the depth with the stem; the stem is round, Ø2.0, its axis 1.7 mm
above the board, 0.84 mm out of a 2.56 mm deep body. Alps' STEP model of
the part measures the same. The ghost's 0.83 mm is the KiCad library
footprint's fab layer. A press moves the cap 0.10 + 0.2 =
0.3 mm: it is then still 0.7 mm proud, its back face 0.63 mm from the
switch body, its flange 0.26 mm under the PCB edge with 0.2 mm of air.

The cap goes in from inside the shell, before the shell is closed, and is
then captive: lip outside, actuator inside, pocket floor below, pocket
ceiling above.

## Display FPC routing

The tail comes off the panel's bottom end, turns down through the PCB slot
and folds back under the board into the connector on the back side —
`G_FPCTail` models that path.

From the panel drawing: tail 12.50 mm wide, 0.30 ± 0.03 mm thick at the
contacts, stiffener 6.0 ± 0.5 mm, 14.30 ± 0.30 mm long past the panel end,
its left edge 8.15 ± 0.3 mm from the panel's left edge — its centre is
0.2 mm left of the panel centre (`fpc_off_y`). Slot, tail ghost and
connector are centred there. Pin 1 is on the left (+Y).

The connector mouth is 5.7 mm inboard of the panel end. With 3.4 mm of the
tail inside the connector (assumed, not from a drawing) 10.9 mm remain
free; folded as a half-circle between the panel's back and the run under
the board (2.7 mm apart) the loop reaches 1.98 mm past the panel end. The
slot's outer edge is 2.2 mm past it.

`G_FPCTail` is an idealisation of that path: square corners, 1.0 mm past
the panel end, 0.3 mm thick throughout.

## Assembly and retention

The bezel carries everything; the bottom shell is the lid.

1. Bezel face down. The panel goes in **from behind**, face against the
   bezel underside. It cannot go through: the window (49.55 × 24.7) is
   smaller than the outline (59.2 × 29.2) — 2.25 mm of overlap on each long
   side, 2.20 mm at the top end, 7.45 mm at the bottom end.
2. Three stops on the bezel underside locate the panel along X, 0.2 mm
   from each end: one at the top end (`PanelStopTop`), two at the bottom
   end either side of the FPC tail (`PanelStopBotA/B`, merged into the
   posts). Along Y the panel is located by the shell walls (0.3 mm per
   side) once closed, and by nothing before that.
3. Foam pad, then the PCB over the two bezel posts, tail through the slot
   into the connector. The posts fix the PCB in X and Y.
4. Battery and speaker in the bottom shell, the four button caps pushed
   into their openings from inside, JST-PH plugged, speaker wires on their
   pads. Until the shell is closed nothing holds a cap in but its own
   weight, on the pocket floor or, shell inverted, on its ceiling: the
   long walls have to stay upright, which the closing swing does.
5. The two hook noses at the bezel's top end go into pockets in the
   shell's +X end wall; the shell swings closed and two screws go in from
   the back face, through the floor and into the heat-set inserts.

The panel has no retention feature of its own. Closed, it is held between
the bezel underside (contact) and the foam on the PCB, the PCB on its
ledges; the hooks and screws are what keep that stack shut.

| Feature                  | Body  | Geometry                                                                                                                     |
| ------------------------ | ----- | ---------------------------------------------------------------------------------------------------------------------------- |
| Posts ×2                 | bezel | Ø4.0, z 3.1 → 11.3, centred at X −37.4 and Y ±10.5 mm                                                                        |
| Insert bosses ×2         | bezel | Ø6.0 × 4.0 mm, z 3.1 → 7.1; hole Ø3.2 × 3.6 mm deep (`insert_l` + 0.6 mm), with Ø2.2 screw clearance above it (`PostPilot`, `BossPilot` cuts) |
| Screw seats ×2           | shell | Floor thickened to 3.0 mm with a Ø5.8 round, Ø2.2 through, existing Ø4.2 × 1.8 mm counterbores from the back                                  |
| Hooks ×2                 | bezel | Tongue 1.2 × 6 × 2.0 mm under the plate, nose 0.9 mm into the wall, z 9.5 → 10.5                                              |
| Hook pockets ×2          | shell | 1.0 mm deep × 6.6 × 1.35 mm, z 9.3 → 10.65; 1.0 mm of wall outside                                                          |
| Screws ×2                | hardware | M2 × 8 mm Phillips or Pozidriv machine screws, e.g. Multicomp Pro `MP007336`; heads sit in the existing Ø4.2 counterbores |

Fit the M2 × 3 mm brass heat-set inserts from the back of the bezel
posts. The Ø3.2 mm bores leave nominally 1.4 mm of wall in the bosses.
Check that the inserts seat without splitting or distorting the bosses
and that the screws engage and seat through repeated assembly.

**Historical — original tapping-pilot design.** The B&F
`MPMS 002 0008 PH` (DigiKey H739-ND) cut its thread into the Ø1.7 mm
printed pilot. The `G_Screw1/2` stand-ins represent that screw envelope.

The hook-and-swing path and minimum clearance during closing were not
re-measured for v0.2. The static boss-to-end-wall gap is 0.5 mm.

## Measured

Volumes, bounding boxes and face counts from the v0.2 rebuild.

| Body                  | Bounding box (mm)  | Volume (mm³) | Faces       |
| --------------------- | ------------------ | ------------ | ----------- |
| `BottomShell`         | 85.8 × 33.8 × 12.5 | 10 356.50    | 152, closed |
| `Bezel`               | 83.55 × 31.5 × 9.4 | 2 007.59     | 66, closed  |
| `ButtonCap1–4 (each)` | 6.6 × 3.21 × 3.1   | 54.52        | 10, closed  |
| `G_PCB`               | 79.95 × 29.3 × 1   | 2 274.32     | 12, closed  |
| `G_SW1–4 (each)`      | 4.5 × 3.39 × 3.3   | 50.34        | 6, closed   |
| `G_Module`            | 11.75 × 10.5 × 2.2 | 271.42       | 6, closed   |
| `G_Antenna`           | 3.75 × 10.5 × 2.2  | 86.62        | 6, closed   |
| `G_Speaker`           | 14 × 20 × 3.2      | 852.05       | 10, closed  |

`G_PCB` computed volume: 79.95 × 29.3 − 2.7 × 14.0 − 2 × π × 2.2² =
2 274.32 mm³ at 1.0 mm thickness. At 1.27 g/cm³ (PETG), the solid-volume
masses are 13.14 g for the shell, 2.55 g for the bezel and 0.07 g per cap.

`inspect.clearance` at a 1 mm threshold checked 29 bodies and reported
0 overlaps, 99 pairs checked, 307 pairs pruned and zero unchecked
pairs. The caps are modelled fully out against the lip.

The button-cut suppression volume, opening ray checks and parameter
rebuild tests from v0.1 were not re-measured for v0.2.

## Antenna keep-out

The rev 2.1 Raytac chip antenna occupies X 35.55 → 39.30, Y ±5.25 and
z 6.7 → 8.9 mm. Its tip is flush with the PCB's +X edge. The cavity end
wall is 1.6 mm beyond the tip and the outside face is 3.6 mm beyond it.
The 15 mm `ant_keepout` remains in the length formula. The actual
panel-to-antenna X gap is 11.25 mm. Exact 3D distances to the
metal-bearing parts were not re-measured for v0.2. See the [PCB keep-out
description](../pcb/README.md) for the copper-free strip and check RF
performance in the assembled case.

**Historical — ESP32-S3 case study.** The old antenna occupied
X 36.8 → 42.8 mm. The study applied a 15 mm clearance in every direction
around the 18 × 6 × 3.1 mm antenna volume. These are the historical
3D distances from `inspect.clearance`.

| To                          | Distance (mm) |                                                     |
| --------------------------- | ------------- | --------------------------------------------------- |
| Display panel               | **15.07**     | governs `ant_keepout`; 0.07 mm of margin            |
| Battery                     | 20.00         |                                                     |
| Switches SW1 / SW3          | 26.64         |                                                     |
| AP2112K                     | 35.33         |                                                     |
| Switches SW2 / SW4          | 42.61         |                                                     |
| Battery lead end            | 50.00         |                                                     |
| MAX17048                    | 50.80         |                                                     |
| USB-C                       | 51.08         |                                                     |
| JST-PH                      | 52.00         |                                                     |
| TP4056                      | 54.30         |                                                     |
| Speaker                     | 60.41         |                                                     |
| FPC connector               | 62.90         |                                                     |
| MAX98357A                   | 65.40         |                                                     |
| FPC tail                    | 68.50         |                                                     |
| Inductor L1                 | 69.35         |                                                     |
| Screws                      | 74.92         |                                                     |
| Microphone                  | 76.85         |                                                     |
| Module body, PCB edge       | 0             | by construction; PCB stops at the antenna base line |
| Bezel hook tongue (plastic) | 0.40          | above the antenna                                   |
| Shell end wall (plastic)    | 0.60          |                                                     |

In that ESP32-S3 study the outer wall was 7.9 mm from the antenna's sides
and 2.6 mm from its tip. The KiCad ESP32-S3 footprint used a T-shaped
keep-out with 15 mm to each side and ahead of the antenna.

## Margins

Nominal gaps from the rebuilt geometry and the 1 mm `inspect.clearance`
run. The boss-to-shell gaps come from the feature dimensions. The
boss-to-component gaps come from the bezel's nearest faces in the run.

| Boss gap | Gap (mm) | Basis |
| -------- | -------- | ----- |
| Cavity end wall | 0.50 | 40.9 − (37.4 + 3.0) |
| PCB ledge | 0.20 | (14.9 − 1.2) − (10.5 + 3.0) |
| Speaker | 0.74 | Rounded speaker stand-in |
| L1 | 0.93 | Inductor stand-in |

| Pair                                | Gap (mm) | Comment                                       |
| ----------------------------------- | -------- | --------------------------------------------- |
| Bezel ↔ display top                 | 0        | Contact by design                             |
| JST-PH ↔ battery lead-end allowance | 0        | Header starts where the allowance ends        |
| Button cap flange ↔ pocket lip      | 0        | Cap modelled fully out                        |
| Button cap ↔ switch actuator tip    | 0.10     | `cap_gap`                                     |
| L1 ↔ shell                          | 0.19     | Nearest faces                                 |
| Bezel post ↔ PCB hole               | 0.20     | Radial clearance                              |
| Button cap ↔ opening and pocket     | 0.20     | `cap_clr` per side; 0.30 mm above the cap     |
| Button cap ↔ PCB                    | 0.204    | Nearest faces                                 |
| Switch ↔ shell pocket               | 0.20     | Below switch body                             |
| USB-C ↔ battery lead-end allowance  | 0.262    | Nearest faces                                 |
| Display ↔ side walls                | 0.30     | `fit`                                         |
| PCB ↔ display                       | 0.32     | `disp_gap`, nominal compressed foam thickness |
| PCB ↔ battery                       | 0.35     | `batt_gap`; swelling allowance unvalidated    |
| USB-C ↔ shell opening               | 0.35     | `usb_clr`                                     |
| AP2112K ↔ shell                     | 0.37     | Nearest faces                                 |
| USB-C ↔ lower right button cap      | 0.48     | Nearest faces                                 |
| Speaker ↔ JST-PH                    | 0.50     | Along X                                       |
| FPC tail ↔ PCB                      | 0.594    | Idealised tail                                |
| Speaker ↔ L1                        | 0.60     | Vertical                                      |
| MAX17048 ↔ SW2                      | 0.65     | Nearest faces                                 |
| AP2112K ↔ battery                   | 0.68     | Nearest faces                                 |
| Microphone ↔ shell                  | 0.70     | Nearest faces                                 |
| FPC tail ↔ bezel                    | 0.78     | Idealised tail                                |
| Antenna ↔ bezel                     | 0.87     | Printed bezel                                 |
| Battery ↔ module body               | 4.50     | X gap from the two stand-in boxes             |
| Antenna ↔ cavity end wall           | 1.60     | `ant_gap` along X                             |

Walls are 2.0 mm at the sides, 1.6 mm at the back and 1.0 mm at the rim
lip and outside each button pocket. Minimum thickness at the rounded
corners, hook-to-pocket gaps and exact pair distances beyond the 1 mm
threshold were not re-measured for v0.2.

## Original blockers

**Historical — original case blockers.** See **Rev 1 board update** for
the measured battery and panel, and the rev 1 USB-C envelope. Case v0.2
includes the insert bosses. Printing and fit checks are pending.

1. **Battery size is the nominal one.** The ghost is 30 × 20 × 7 mm from
   `docs/DESIGN.md`. EEMB's own product page and the retail listing both
   give 20.5 × 32.0 × 7.3 mm (read from search results; neither says which
   part of the 32 mm is full thickness). 20.5 mm fits (27.4 mm between the
   ledges, 22.4 mm between the switch bodies on either side of the cell). 7.3 mm uses the
   whole 0.3 mm gap under the PCB. The extra 2 mm of length is taken as the
   protection board and lead end: `G_BattPCM` reserves 2.0 mm past the
   cell's −X end up to z = 5.6, and nothing but the USB-C (0.23 mm above
   it) is near. If the real cell is 32 mm at full thickness it meets the
   JST-PH header. Needs a calliper on the cell.
2. **Which face of the FPC tail carries the contacts is not stated** in
   the panel specification. With the fold modelled here, contacts on the
   tail's front face need a top-contact connector, contacts on its back
   face a bottom-contact one. Both variants (Hirose FH12A / FH12) share
   one footprint and the same 5.6 × 15.1 × 2.0 mm ghost; both are on the
   shopping list. Look at the panel before soldering.
3. **Screw thread in printed plastic is untested.** A machine screw in a
   Ø1.7 printed pilot, 6.7 mm engaged, in a Ø4.0 post: whether it holds
   and whether the post splits depends on the print.
4. **USB-C shell legs.** The C668623 drawing recommends a 1.6 mm board;
   this one is 1.0 mm. The leg length is not dimensioned — scaled from the
   drawing it is about 1.0 mm, flush with the board's display side. If the
   legs come through they have to be trimmed: there is 0.4 mm to the panel.

## Unvalidated

- Component heights for the JST-PH header (5.5), TP4056 (1.75), MAX17048
  (0.75) and AP2112K (1.45, the SOT-23-5 package maximum) are recalled
  datasheet values; KiCad's 3D models are not installed on this machine
  to check them against. FPC connector (2.0), USB-C (3.16), inductor
  (3.0), switch (3.3) and MAX98357A (0.75) are from their drawings or
  `docs/DESIGN.md`.
- Button caps: the 0.2 mm sliding fit and the 0.10 mm of free play are
  nominal, not printed. A printed 3.1 mm cap in a 3.6 mm opening may bind
  or rattle; `cap_clr` and `cap_gap` are the two numbers to tune.
- The switch ghost is one 4.5 × 3.39 × 3.3 mm box: body and stem are not
  modelled apart, so the 0.10 mm to the cap is to the box's front face,
  and the real stem is Ø2.0 inside it. In Alps' STEP model the terminals
  reach 0.15 mm further inboard than the body (3.55 mm deep overall);
  the ghost stops at the body.
- Alps asks for a flat keying face of Ø2 or more and at most 3° of tilt
  (specification, D8 and D9). The cap's face is flat; its 0.5 mm of play
  in Z over 3.21 mm of depth allows about 9°.
- Nothing but the switch stops a cap pushed past its 0.3 mm: a fingertip
  only meets the wall after 1.0 mm. The switch's stop strength is 30 N
  for 15 s (specification, 7.4).
- The display-boost parts other than L1 have no ghost. Clearance to the
  parts underneath was not re-measured for v0.2.
- The mated JST-PH plug and its leads need a dry-fit. The header's mouth
  faces −Y and its leads have to turn back toward the battery.
- The closing swing and insert fit need a printed test.
- The bezel bears on the panel with no nominal gap. With the foam too
  thick or the print too tall the panel is squeezed; nothing here limits
  that force.
- The floor ribs locate the battery and speaker. Retention and
  compression of their pads or gaskets need a dry-fit.
- The mic chimney and speaker gasket are modelled with 0.5 mm compressed
  gasket thickness. Check the acoustic seals and speaker back volume.
- Check USB-C plug engagement with the 1.0 mm recess.
- The 9.64 mm USB opening, 7.0 mm button pockets and 6.6 mm hook pockets
  need a bridge test. Check the 1.0 mm rim lip and the posts where they
  meet the 1.2 mm bezel plate.

## Recommended tests

1. Dry-fit a populated rev 2.1 board. Check that the post holes align
   and the board seats on the ledges with the speaker and L1 in place.
2. Print shell, bezel and four caps in PETG; check bezel fit in the rabbet
   (0.15 mm/side), that the hooks engage and the case swings closed with
   the posts clearing the end wall, and that the PCB ledge prints clean
   without support. Check that each cap slides freely in its opening and
   that the pocket ceiling bridged without sagging onto it.
3. With a populated board in: every button clicks, returns, and does not
   click when the case is squeezed across its width.
4. Heat-set the selected M2 × 3 mm inserts in a printed bezel. Check
   that the bosses stay intact, the inserts hold and the M2 × 8 mm
   screws seat in the counterbores through repeated assembly.
5. Dry-fit battery, speaker, the JST-PH plug with its leads, and a USB-C
   plug through the opening.
6. Fold a real panel's tail through a 2.7 mm slot in a scrap board and
   check it reaches a connector 5.7 mm inboard without strain.
7. Check the Raytac module's antenna clearance in the redesigned case.
   Measure RSSI at a fixed distance with the display in place, then
   repeat with the +X end held in a fist.

---

Licence: [CC-BY-SA-4.0](LICENSE).
