# ARA — case (bottom shell + screen bezel + button caps) — v0

**2026-12-18 (PCB rev 2, nRF52840):** `G_Module` and `G_Antenna` now stand in for the Raytac
MDBT50Q-1MV2 (10.5 × 15.5 × 2.2 mm, centred at X 29.05, chip antenna X 33.05 → 36.8, flush with
the PCB edge); parameters `nrf_cx`, `nrf_l`, `nrf_w`, `nrf_h`, `nrf_ant`. The old `mod_*`/`ant_*`
parameters still set the PCB length, the battery position and the cavity length, so nothing else
moved. Shell and bezel are unchanged (same volumes); `inspect.clearance` over the 29 bodies: no
overlap. The other rev 2 changes are flat pads (SWD row, speaker pads) or 0402 parts with no stand-in.
The rev 1 antenna overhung the PCB by 6 mm; rev 2 leaves 6.6 mm of empty cavity past the PCB edge.

**Heat-set inserts: do not fit at the current posts.** An M2 insert needs a Ø3.2 hole in a boss of
about Ø6. Around each post (X −39.9, Y ±11.5) the boss is pinched by the PCB ledge (Y 13.7), the
speaker (X −37.6) and L1 on the board (X −37.08), which leaves 0.4–0.6 mm of wall. Until the posts
move, the case keeps the Ø1.7 mm pilot that M2 × 8 mm machine screws (e.g. Multicomp Pro `MP007336`)
tap into.

**Status: geometry built and overlap-checked, not printed, not fit-tested.**
**v0.1 (2026-12-12):** stand-ins follow the rev 1 routed board; mic chimney, battery and speaker
ribs added. See **Rev 1 board update** for battery and panel measurements.
Rectangular, 90.8 × 33.8 × 12.5 mm assembled, 35.8 mm across the button
caps. Three printable parts (shell, bezel, one button cap printed four
times) and 23 component ghosts in one SolidCraft design;
`inspect.clearance` over all 29 bodies reports no overlap. See
**Original blockers** for the issues identified before printing.

![iso view](ara_case_iso.png)

The iso view shows the right long wall (USB-C opening, two button caps)
with the top end toward the lower right. Back face (top end to the right,
speaker grille and the two screws at the bottom end):

![back view](ara_case_back.png)

## Files

| File                                    | Content                                                                                         |
| --------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `ara_case.sc`                           | SolidCraft source: parameters, shell, bezel, the four caps (`ButtonCap1`–`4`), all ghosts (`G_*`) |
| `ara_bottom_shell.stl`                  | Bottom shell, as modelled (Z up, back face on the bed)                                          |
| `ara_bezel.stl`                         | Screen bezel with its posts, hooks and panel stops, as modelled (flip to print front-face down) |
| `ara_button_cap.stl`                    | Button cap, as modelled (prints as it lies, no support); one shape, print 4                     |
| `ara_case_assembly.step`                | All 29 bodies, for import into other CAD                                                        |
| `ara_case_iso.png`, `ara_case_back.png` | Renders of the current model                                                                    |

## Axes and orientation words

Model axes: X along the length, Y across the width, Z from the back face
(z = 0) to the front (display side). Origin at the centre of the outline.

| Word                  | Meaning in the model                            | What is there                                          |
| --------------------- | ----------------------------------------------- | ------------------------------------------------------ |
| **top** (end)         | **+X**, the end with the two plastic hooks      | Antenna, hooks. No metal.                              |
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
| 8.55 → 8.9  | gap battery → PCB (`batt_gap` 0.35)                                                                                                                    |
| 8.9 → 9.9   | PCB (`pcb_t` 1.0), every component on its back-facing side; tallest: JST-PH header 3.4 → 8.9, switches 5.6 → 8.9, USB-C 5.74 → 8.9, module 5.8 → 8.9, inductor L1 5.9 → 8.9 |
| 9.9 → 10.22 | foam pad, compressed (`disp_gap` 0.32)                                                                                                                 |
| 10.22 → 11.3 | display panel (1.08)                                                                                                                                  |
| 11.3 → 12.5 | bezel (`bezel_t` 1.2), flush with the shell rim; its underside bears on the panel border (`top_gap` 0)                                                 |

The PCB rests on a 1.2 mm ledge (`ledge`) running along both long walls at
z = 8.9, interrupted at the four switches and at the USB-C. The bezel drops
into a rabbet in the rim: 1.0 mm outer lip (`lip`), 0.15 mm fit per side
(`bez_fit`).

## Layout (XY)

Length is set by one sum, all named parameters:

`cav_l = fpc_fold 6.0 + disp_l 59.2 + ant_keepout 15.0 + ant_l 6.0 + ant_gap 0.6 = 86.8`,
`L = cav_l + 2·wall = 90.8`. Width: `W = disp_w 29.2 + 2·fit 0.3 + 2·wall 2.0 = 33.8`.

`fpc_fold = post_clear 1.5 + post_d 4.0 + 0.5 = 6.0` is the strip between
the bottom end wall and the panel. With the USB-C on a long wall it is no
longer set by the receptacle but by the two bezel posts, which stand in
that strip because the panel fills the full width everywhere else and the
top end must stay metal-free. 87.8 mm (`fpc_fold` 3.0, the FPC fold alone)
is not reachable with Ø4.0 posts for M2 screws at the bottom end: the
posts need 1.5 mm to the end wall to swing in (see **Assembly**), their
own 4.0 mm, and 0.5 mm to the panel.

That strip also sets the board area. The floor is used end to end —
posts 5.8, speaker 14.0, a 9.9 mm zone for the tall parts, battery 30.0,
0.5, module and antenna 25.5, 0.6 — so every millimetre taken off
`fpc_fold` comes out of the 9.9 mm zone (`models/pcb/README.md`, *Margins*).
At 6.0 that zone is full.

| Item                           | X range            | Y range             | Note                                                                                             |
| ------------------------------ | ------------------ | ------------------- | ------------------------------------------------------------------------------------------------ |
| PCB                            | −43.15 → 36.8      | ±14.65              | one slot and two post holes, below                                                               |
| Display outline                | −37.4 → 21.8       | ±14.6               | FPC end at −X (bottom)                                                                           |
| Display active area            | −29.45 → 19.10     | ±11.85              | from the panel drawing, see **Display window**                                                   |
| Bezel window                   | −29.95 → 19.60     | ±12.35              | active area + 0.5 margin                                                                         |
| nRF52840 module body (rev 2)   | 21.3 → 33.05       | ±5.25               | on the PCB back side                                                                             |
| Antenna (rev 2)                | 33.05 → 36.8       | ±5.25               | end of the module, flush with the PCB edge; copper-free on all layers                            |
| Battery                        | −13.2 → 16.8       | ±10.0               | on the floor; nothing can sit on the PCB above it                                                |
| Battery lead end (`G_BattPCM`) | −15.2 → −13.2      | ±10.0               | allowance, z 1.6 → 5.6 only; see Blocking 1                                                      |
| Speaker                        | −37.6 → −23.6      | ±10.0               | on the floor, 20 mm side along Y; grille 3 × 5 holes Ø1.5, pitch 3.0, centred under it           |
| USB-C                          | −23.22 → −14.28    | −15.9 → −8.55       | right wall, under the PCB, z 5.74 → 8.9; mouth 1.0 mm behind the wall's outer face (`usb_recess`) |
| FPC slot in the PCB            | −39.6 → −36.9      | −6.8 → 7.2          | `fpc_slot` 2.7 × `fpc_slot_w` 14.0, centred on the tail                                          |
| FPC connector                  | −31.7 → −26.1      | −7.35 → 7.75        | PCB back side, mouth toward the slot, 5.7 mm inboard of the panel end (`fpc_run`)                |
| JST-PH header                  | −23.1 → −15.2      | 4.2 → 11.8          | mouth toward −Y                                                                                  |
| Inductor L1 (`G_L1`)           | −37.08 → −33.08    | 9.42 → 13.42        | the one display-boost part taller than 1.35 mm                                                   |
| Bezel posts / screws           | x = −39.9          | y = ±11.5           | Ø4.0 posts through Ø4.4 PCB holes                                                                |
| Bezel hooks                    | at the +X end wall | 6 → 12 on each side | plastic only                                                                                     |
| Buttons                        | centred at x = ±8  | both long walls     | openings 5.2 × 3.6 mm, z 5.4 → 9.0; behind the outer 1.0 mm of wall a 7.0 mm wide flange pocket  |
| Switches                       | ±5.75 → ±10.25     | ±11.2 → ±14.59      | PCB back side, z 5.6 → 8.9 (`sw_h` 3.3), stem toward the wall; beside the battery, not above it  |
| Mic port                       | x = −41.375        | y = 0               | Ø1.0 through the bezel and a Ø3.0 chimney down to 0.5 mm above the PCB (gasket)                 |

**Battery access:** by full split — two screws out, shell off, unplug the
JST-PH from the PCB's back side.

## Rev 1 board update

Stand-ins moved to the [routed rev 1 board](../pcb/README.md#rev-1-placement-changes):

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

The panel is the one whose drawing the model already used, so window, active area and tail
position stand. The tail's gold contacts are on the panel's front face; after the U-fold down
through the slot and back under the board they face away from the PCB, which is what the
top-contact FH12A wants. Pin 1 is on the +Y side, as modelled. Peel the red tab (protective film)
before assembly.

The stack keeps its height: the thicker panel takes 0.08 mm from the foam (`disp_gap` 0.40 →
0.32) and the thinner battery gives it back (`batt_gap` 0.30 → 0.35). The battery ribs follow
`batt_w`; side play is 0.32 mm per side.

Still open: **swelling allowance**: 0.35 mm battery → PCB is about 5 % of the pack's thickness; a
Li-Po can grow more over its life. Antenna keep-out table and margins below are from v0 (the moved
ghosts changed some by < 1 mm). Known: 4 non-manifold edges where
the screw counterbores are tangent to the screw pads (also in v0); slicers repair them.

## Display window

Good Display's mechanical drawing of the GDEY0213B74 gives what the model
needed: along the length the active area starts 0.45 + 1.45 + 0.40 + 0.40 =
2.70 mm from the panel's top (non-FPC) end (`act_top`) and stops 7.95 mm
short of the FPC end; across the width it is centred, 2.75 mm per side. The
active area therefore sits 2.625 mm toward the top of the outline
(`act_off_x = disp_l/2 − act_top − act_l/2`), and the window follows it.

How far the display could be moved toward the top:

- **The panel: 0 mm.** Its top end is at x = 21.8, exactly `ant_keepout`
  15.00 mm behind the antenna base line (x = 36.8). Measured in 3D the
  panel is 15.07 mm from the antenna (it lies 1.4 mm higher); the keep-out
  would be met down to 14.93 mm of horizontal distance, 0.07 mm closer.
  That 0.07 mm is left as margin.
- **The window: 2.625 mm**, from centred on the outline to centred on the
  real active area. Its top edge is now 2.20 mm from the panel's top end,
  17.20 mm from the antenna base line. It cannot go further: 0.5 mm beyond
  the active area it already shows 0.1 mm of the border outside the
  drawing's 49.35 × 24.50 viewing area, and past that the opening would
  only uncover dead panel.

Result on the front face: 25.8 mm of bezel above the window, 15.45 mm
below; the window's centre is 5.18 mm below the centre of the case. That
remainder is the antenna zone itself (15.0 keep-out + 6.0 antenna + 0.6
gap + 2.0 wall, against 6.0 + 2.0 at the bottom); only `ant_keepout`
changes it.

## USB-C

On the right long wall (−Y), centre 26.65 mm from the bottom end's outer
face (`usb_x`), between the screw post and the lower right button: 3.3 mm
of wall remain between its opening and the button opening. The opening is
a stadium, 9.64 × 3.90 mm, end radius 1.95 — the shell outline 8.94 × 3.2
plus `usb_clr` 0.35 all round — cut through the 2.0 mm wall and the 1.2 mm
ledge. The ghost is the same stadium without clearance, 7.15 mm deep.

The receptacle is the **SHOU HAN TYPE-C 6P(073)**, LCSC C668623, the
on-board version of the family: its body sits on the PCB's back side and
overhangs the board edge by 1.25 mm. Body 8.94 × 3.2 mm, 6.80 mm shell
depth, 7.15 mm overall, from its drawing. The `CB1.6` version previously
listed is a sunk-board type: its shell sits 1.60 mm into a board cut-out,
which on this 1.0 mm board comes out 0.6 mm on the display side, into a
0.4 mm gap. On the end wall that spot was clear of the panel; on a long
wall the panel covers it. Same shell, same pads, different mounting.

On the long wall the receptacle is no longer in series with the display
FPC, which is where the 3.0 mm of length came from.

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
   the back face, through the floor, into the posts.

The panel has no retention feature of its own. Closed, it is held between
the bezel underside (contact) and the foam on the PCB, the PCB on its
ledges; the hooks and screws are what keep that stack shut.

| Feature                  | Body  | Geometry                                                                                                                     |
| ------------------------ | ----- | ---------------------------------------------------------------------------------------------------------------------------- |
| Posts ×2                 | bezel | Ø4.0, z 3.1 → 11.3, pilot Ø1.7 × 7.2 deep (z 3.0 → 10.2); 1.5 mm from the end wall, 0.5 mm from the panel end                |
| Screw seats ×2           | shell | floor thickened to 3.0, Ø2.2 through, Ø4.2 × 1.8 counterbore from the back                                                   |
| Hooks ×2                 | bezel | tongue 1.2 × 6 × 2.0 under the plate, nose 0.9 mm into the wall, z 9.5 → 10.5                                                |
| Hook pockets ×2          | shell | 1.0 deep × 6.6 × 1.35, z 9.3 → 10.65; 1.0 mm of wall left outside                                                            |
| Screws ×2 (`G_Screw1/2`) | ghost | **M2 × 8 pan head Phillips machine screw**, B&F `MPMS 002 0008 PH` (DigiKey H739-ND); head Ø3.85 × 1.52, shank drawn at Ø1.6 |

**Original tapping-pilot design (superseded 2026-12-17).** The design
used M2 rather than M1.6 because neither LCSC nor DigiKey listed a
thread-forming screw for plastic in either size, and M2 × 0.4 machine
screws are the stock item; the screw cuts its own thread in the printed
Ø1.7 pilot. 8 mm rather than 5 mm (the other length DigiKey stocks; there
is no 6 mm): the head seats at z = 1.8, the tip reaches z = 9.8, 6.7 mm
inside the post against 3.7 mm, and stays 0.4 mm short of the pilot's end
and 1.77 mm from the panel.

Closing: the post tips are 9.4 mm below the bezel's top face and 83 mm
from the hook line, so they swing about 9.4² / 83 ≈ 1.1 mm toward the end
wall as they enter. `post_clear` is 1.5 mm.

No metal at the antenna end: the hooks are printed, the screws are 74.9 mm
from the antenna.

## Measured

Volumes and boxes (`measure`):

| Body          | Bounding box (mm)  | Volume measured | Faces      |
| ------------- | ------------------ | --------------- | ---------- |
| `BottomShell` | 90.8 × 33.8 × 12.5 | 10 899.44 mm³   | 136, closed |
| `ButtonCap1`  | 6.6 × 3.21 × 3.1   | 54.52 mm³       | 10, closed |
| `Bezel`       | 88.55 × 31.5 × 9.4 | 2 123.54 mm³    | 58, closed |
| `G_PCB`       | 79.95 × 29.3 × 1.0 | 2 274.32 mm³    | 12, closed |
| `G_SW1`       | 4.5 × 3.39 × 3.3   | 50.34 mm³       | 6, closed  |

`G_PCB` computed: 79.95 × 29.3 − 2.7 × 14.0 − 2 × π × 2.2² = 2 274.32 mm².
Cap computed: 6.6 × 1.21 × 3.1 + 4.8 × 2.0 × 3.1 = 54.52 mm³; the three
other caps measure the same. The four button cuts (opening and pocket)
computed: 4 × (5.2 × (1.2 × 3.5 + 2.0 × 3.6) + 1.8 × (1.2 × 3.5 +
1.0 × 3.6)) = 293.28 mm³ off the shell; measured 293.28 (shell with the
eight cuts suppressed: 11 083.69). Shell and bezel were not otherwise
recomputed by hand. Solid-volume mass at 1.27 g/cm³ (PETG): 13.7 g
shell, 2.7 g bezel, 0.07 g per cap.

Overlap check, all 29 bodies (`inspect.clearance {}`), verbatim:

```
{"bodies":29,"ms":498.847574,"near":[],"nearest":{},"overlaps":[],
 "pairs_checked":78,"pairs_pruned":328,"pairs_reused":46,"truncated":false,
 "unchecked":[]}
```

The caps are modelled fully out, against the lip.

Openings, checked with rays (`view.pick`): a ray along +Y at the USB-C
centre (z = 7.3) reaches the receptacle mouth at y = −15.9 without touching
the shell, and hits the wall at y = −16.9 when lowered to z = 3.0; a ray
down the mic port axis reaches the PCB at z = 9.9; rays at x = −29.4 and
x = −5.35 reach the panel, rays at x = −30.4, 19.9 and 20.4 stop on the
bezel.

Parameter test (`check_parameters {ant_keepout: 10, batt_h: 8, post_d: 4.4,
act_top: 3.2, sw_h: 3.0}`): `errors: []`, shell rebuilds to 86.2 × 33.8 ×
13.5 mm, the switch ghosts to 3.0 mm under the raised board (z 6.9 → 9.9)
and the caps to 2.8 mm, design restored. Ghost positions across the
width (Y) are plain numbers; along the length they follow `cav_l`, except
`G_AP2112K`, placed with plain numbers, and the switches, which follow
`btn_x`. The switches' height is `sw_h`; openings, pockets and caps
follow it through `btn_h`.

Caps and pockets (`check_parameters {btn_x: 10, cap_clr: 0.3, cap_proud:
1.5}`): `errors: []`, caps move to x = ±10 and rebuild to 6.4 × 3.71 ×
2.9 mm, design restored. Across the width the cap's back face follows
`sw_tip` (14.59), a parameter holding the ghosts' plain-number actuator
position.

## Antenna keep-out

The clearances below are from the ESP32-S3 case study (antenna then at X 36.8 → 42.8). For rev 2
the PCB README gives the plan-view distances from the Raytac keep-out; check against Raytac and
Nordic guidance and range-test.

Rule applied: no metal-bearing part of the device within 15 mm of the
antenna volume (18 × 6 × 3.1 mm box), measured in 3D, in every direction —
stricter than a sideways/forward-only reading. Distances from `G_Antenna`
(`inspect.clearance`, exact faces):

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

What this does **not** cover: the outside world. The outer wall is 7.9 mm
from the antenna's sides and 2.6 mm from its tip, so a hand or a metal
surface against the +X end is inside 15 mm regardless of the case.

The 15 mm between display and antenna is the largest single term in the
length after the panel. KiCad's library footprint for this module draws
the keep-out as a T (15 mm to each side and ahead of the antenna, nothing
behind its base line); under that reading `ant_keepout` could shrink
toward 0, the case toward ~76 mm, and the window toward the middle of the
face. Left at 15 here; it is one parameter if an RF test says otherwise.

## Margins

Smallest gaps, measured with `inspect.clearance {clearance: 2.6}`; the
button-cap rows with `{clearance: 0.6}`:

| Pair                                | Gap (mm)             | Comment                                                         |
| ----------------------------------- | -------------------- | --------------------------------------------------------------- |
| Bezel ↔ display top                 | 0                    | contact by design; tolerance is taken by the foam, not by a gap |
| JST-PH ↔ battery lead-end allowance | 0                    | by construction: the header starts where the allowance ends     |
| Button cap flange ↔ pocket lip      | 0                    | contact by design: the cap is modelled fully out                |
| Screw shank ↔ post pilot            | 0.05                 | radial; the thread is meant to cut into the post                |
| Button cap ↔ switch actuator tip    | 0.10                 | `cap_gap`; against the ghost's 4.5 mm wide face                 |
| Hook nose ↔ pocket                  | 0.10 end, 0.15 above | from the feature dimensions; lets the top end lift 0.15         |
| Bezel post ↔ PCB hole               | 0.20                 | radial                                                          |
| Button cap ↔ opening, ↔ pocket      | 0.20                 | `cap_clr`, from the parameters; 0.30 above the cap              |
| Button cap ↔ PCB                    | 0.20                 | edge to edge, 0.04 across and 0.2 down                          |
| Switch body ↔ pocket floor          | 0.20                 | under the body; the ledge is cut away over its whole height     |
| USB-C ↔ battery lead-end allowance  | 0.23                 | allowance top z 5.6, receptacle from z 5.7                      |
| Display ↔ side walls                | 0.30                 | `fit`                                                           |
| PCB ↔ battery                       | 0.30                 | **no swelling allowance** for the Li-Po                         |
| USB-C shell ↔ opening               | 0.35                 | `usb_clr`                                                       |
| PCB ↔ display                       | 0.40                 | foam, compressed thickness, not chosen                          |
| AP2112K ↔ battery, ↔ ledge wall     | 0.40                 | in the 3.7 mm strip beside the battery                          |
| Battery ↔ module                    | 0.50                 | `batt_mod_gap`                                                  |
| Bezel post ↔ panel end              | 0.50                 | from the parameters                                             |
| Speaker ↔ JST-PH                    | 0.50                 | along X                                                         |
| Antenna ↔ end wall                  | 0.60                 |                                                                 |
| Inductor L1 ↔ ledge wall            | 0.60                 |                                                                 |
| FPC tail ↔ slot edge                | 0.64                 | idealised tail                                                  |
| Microphone ↔ end wall               | 0.70                 |                                                                 |
| FPC tail ↔ bezel underside          | 0.70                 | idealised tail                                                  |
| Bezel post ↔ speaker                | 0.75                 | speaker drawn as a box; the real frame is oval                  |
| Battery ↔ MAX17048                  | 0.80                 |                                                                 |
| Screw head ↔ speaker                | 0.82                 |                                                                 |
| TP4056 ↔ USB-C                      | 0.90                 |                                                                 |
| Battery ↔ USB-C                     | 1.08                 |                                                                 |
| Speaker top ↔ inductor L1           | 1.10                 | vertical                                                        |
| Battery ↔ switches                  | 1.20                 | across; the two overlap in height, z 5.6 → 8.6                  |
| MAX98357A ↔ ledge wall              | 1.20                 |                                                                 |
| Bezel post ↔ inductor L1            | 1.35                 |                                                                 |
| Speaker ↔ USB-C                     | 1.59                 |                                                                 |
| FPC connector ↔ inductor L1         | 1.60                 |                                                                 |
| Microphone ↔ FPC tail               | 1.65                 |                                                                 |
| Screw tip ↔ display                 | 1.77                 |                                                                 |
| Battery ↔ JST-PH                    | 2.00                 | filled by the lead-end allowance below z 5.6                    |
| Speaker top ↔ FPC connector         | 2.10                 | vertical                                                        |
| Speaker ↔ TP4056                    | 2.35                 |                                                                 |

Walls: 2.0 mm sides, 1.6 mm back, 1.0 mm rim lip, 1.0 mm outside each
button pocket (0.9 mm wide each side of the opening). At the four corners the
cavity is square inside a 4 mm outer radius, so the wall thins to 1.17 mm
and the bezel seat narrows to 0.17 mm there (computed, not measured).

## Original blockers

The list below records the v0 issues. See **Rev 1 board update** for
the measured battery and panel, and the rev 1 USB-C envelope. The boss
resize and fit checks are pending.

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
  to check them against. FPC connector (2.0), USB-C (3.2), inductor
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
- The display-boost parts other than L1 (diodes ≤ 1.35 mm, the rest
  lower) have no ghost. They sit under the board where the nearest thing
  below is the speaker, 4.1 mm down, or the floor.
- The mated JST-PH plug and its leads are not modelled. The header's mouth
  faces −Y; the board keeps 3.9 mm in front of it free of parts
  (`models/pcb/README.md`), and the leads have to turn back toward the
  battery within the 9.9 mm zone.
- Closing the case: the hook-and-swing motion has not been simulated; the
  1.1 mm swing above is arithmetic.
- The bezel bears on the panel with no nominal gap. With the foam too
  thick or the print too tall the panel is squeezed; nothing here limits
  that force.
- Nothing fixes the speaker or the battery.
- Mic path: 1.4 mm of open air between the PCB top and the bezel underside
  at the port; needs a gasket or a printed chimney.
- Speaker has no gasket to the grille and no defined back volume.
- 1.0 mm USB-C recess vs. plug engagement.
- The ledge is interrupted for 9.64 mm at the USB-C, 2.43 mm from the lower
  right switch's 7.0 mm interruption (5.2 mm before the cap pockets).
- Printability: the USB opening is a 9.64 mm bridge with rounded ends in a
  3.2 mm thick wall section, the button pockets 7.0 mm (5.2 mm in the
  outer 1.0 mm) over a 3.6 mm tall cut, the hook pockets 6.6 mm; the rim lip is 1.0 mm (2 perimeters at 0.4 mm); the posts are
  8.2 mm tall on a 1.2 mm plate.

## Recommended tests

1. Re-run the clearance check with the nRF52840 board stand-ins, the
   measured battery and display, and the resized bosses.
2. Print shell, bezel and four caps in PETG; check bezel fit in the rabbet
   (0.15 mm/side), that the hooks engage and the case swings closed with
   the posts clearing the end wall, and that the PCB ledge prints clean
   without support. Check that each cap slides freely in its opening and
   that the pocket ceiling bridged without sagging onto it.
3. With a populated board in: every button clicks, returns, and does not
   click when the case is squeezed across its width.
4. Fit the brass heat-set inserts in the resized bosses. Check that the
   M2 × 8 mm screws seat and hold through repeated assembly.
5. Dry-fit battery, speaker, the JST-PH plug with its leads, and a USB-C
   plug through the opening.
6. Fold a real panel's tail through a 2.7 mm slot in a scrap board and
   check it reaches a connector 5.7 mm inboard without strain.
7. Check the Raytac module's antenna clearance in the redesigned case.
   Measure RSSI at a fixed distance with the display in place, then
   repeat with the +X end held in a fist.

---

Licence: CC-BY-SA-4.0.
