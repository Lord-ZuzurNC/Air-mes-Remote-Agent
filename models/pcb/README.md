# ARA PCB placement, schematic rev 1

**2026-12-17:** This is the ESP32-S3 rev 1 schematic and four-layer
autorouted PCB record. The [nRF52840 decision](../../docs/DESIGN.md#mcu--nrf52840-decided-2026-12-17)
supersedes rev 1. The schematic and layout redraw is pending. Check the
new antenna keep-out against Raytac and Nordic guidance before laying out
the new board.

**Does it fit? Yes, at nominal case dimensions.** All 72 schematic
footprints fit on F.Cu in the existing 79.95 × 29.3 mm outline.
Required added case length for placement is **0 mm**. The case still
needs the component-envelope updates below. Physical assembly and fabrication acceptance remain open.

## Files and regeneration

| File | Purpose |
| --- | --- |
| `kicad/ara.net` | KiCad schematic export and the source of refs, footprint IDs, values and pad nets |
| `kicad/gen_floorplan.py` | Case datums, placements, checks and KiCad text generation |
| `kicad/ara.kicad_pcb` | Routed board paired with `ara.kicad_sch` through `ara.kicad_pro` |
| `kicad/route.py` | KiCad-to-Specctra export, Freerouting and KiCad copper import |
| `kicad/ara_copper.svg` | Combined four-layer copper plot with the In1.Cu plane filled |
| `kicad/ara.kicad_pro`, `kicad/ara.kicad_dru` | KiCad project constraints and fab-specific DRC rules |
| `kicad/ara_floorplan.svg` | Placement plot with copper pads, fabrication and courtyard outlines, case notes and board edges |
| `kicad/drc_report.txt` | Full KiCad 10.0.6 DRC and schematic-parity report |
| [SCHEMATIC.md](SCHEMATIC.md) | Circuit, pin assignments and rev 1 BOM changes |

The earlier `ara_floorplan.kicad_pcb` was superseded by `ara.kicad_pcb`.
The SVG keeps its original filename. Run from `kicad/` with the KiCad
system footprints and project footprint table available.

```sh
python3 gen_floorplan.py
python3 route.py
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones \
  --output drc_report.txt ara.kicad_pcb
kicad-cli pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet \
  --check-zones --layers Edge.Cuts,F.Cu,In1.Cu,In2.Cu,B.Cu \
  --output ara_copper.svg ara.kicad_pcb
kicad-cli pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet \
  --layers Edge.Cuts,F.Cu,F.Fab,F.CrtYd,Dwgs.User,Cmts.User --output ara_floorplan.svg ara.kicad_pcb
```

The generator requires one placement per netlist footprint and checks
all 269 numbered pin assignments, including 23 KiCad-generated singleton
nets for open pins, against the library pad numbers. It checks courtyards
against other footprints, the cut-outs and the rule areas, with a split
bounding box for U1's T-shaped courtyard. The height checks use the
nominal case stack and component envelopes.

## Stackup and fabrication rules

JLCPCB offers nominal **1.0 mm** four-layer FR-4. The board keeps that
thickness and uses the published 1.0 mm JLC7628 build, with 1 oz outer
and 0.5 oz inner copper. The table shows JLCPCB's nominal material
values. Their quoted finished board thickness has a ±10% tolerance.
[JLCPCB rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) ·
[JLCPCB 1.0 mm four-layer stackup](https://cart.jlcpcb.com/client/template/placeOrder/impedance.html)

| Layer or dielectric | Thickness (mm) | Planned use or material |
| --- | ---: | --- |
| F.Cu | 0.035 | Components and routing, device back |
| Dielectric 1 | 0.2104 | 7628 prepreg |
| In1.Cu | 0.0152 | GND plane |
| Dielectric 2 | 0.400 | FR-4 core |
| In2.Cu | 0.0152 | Power and routing |
| Dielectric 3 | 0.2104 | 7628 prepreg |
| B.Cu | 0.035 | Routing, display side |

The board file stores the physical stackup and layer intent. KiCad
stores the DRC settings for that board in the matching project and
custom rule files. The multilayer capability minima and routing
defaults below are in millimetres. The 0.15 mm via drill is a published
capability with a price surcharge. The default via is 0.30 mm drill in
0.60 mm copper. [JLCPCB rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)

| Check | Minimum (mm) |
| --- | ---: |
| Track width / copper spacing | 0.09 / 0.09 |
| Via drill / copper diameter | 0.15 / 0.25 |
| Via / plated pad annular ring | 0.05 / 0.15 |
| Hole-to-hole / pad-hole to pad-hole | 0.20 / 0.45 |
| Copper to routed edges, slots and post openings | 0.20 |
| Hole-to-copper board minimum | 0.20 |
| Plated slot width / round NPTH diameter | 0.50 / 0.50 |
| Pad to track / different-net SMD pad to pad | 0.10 / 0.15 |
| Solder-mask web for green, red or yellow mask | 0.10 |

## Outline and case datums

Board coordinates are case coordinates + (100, 100) mm. In the view
from the back, case +X is right toward the antenna and +Y is down.
The USB wall is at −Y. All parts are on the back-facing F.Cu. The
B.Cu side faces the display across a 0.4 mm compressed gap.

The outline is x −43.15 through 36.8, y ±14.65. The 2.7 × 14 mm
FPC slot runs x −39.6 through −36.9, y −6.8 through 7.2. The two
Ø4.4 mm post holes remain at (−39.9, ±11.5).

| Rule area | Case coordinates (mm) | Restriction |
| --- | --- | --- |
| `ANT_KEEPOUT_A`, `ANT_KEEPOUT_B` | x 21.8 to 36.8, \|y\| 9.75 to 14.65 | No tracks, vias, pads, pours or footprints, on all four copper layers |
| `BATTERY_NO_PARTS` | x −13.2 to 16.55, y ±10 | Footprints excluded. Beyond the rule area's upper X bound, U1's courtyard starts at x 16.6 and its body at x 17.3. |
| `FPC_TAIL_NO_PARTS` | x −36.9 to −32.2, y −6.05 to 6.45 | Footprints excluded |
| `JST_PLUG_NO_PARTS` | x −23.1 to −15.2, y 0.3 to 3.5 | Footprints excluded |

U1's library antenna rule starts at the +X board edge and extends
outward. The separate on-board antenna strips preserve the case keep-out.
The long-wall ledge starts at |y| = 13.7 with relieved pockets for J1
and the four switches. The JST-PH is the only 5.5 mm part and stays in
the existing 9.9 mm tall-part bay. The speaker leaves 4.1 mm below the
board. The check reserves 0.4 mm of that gap and L1's 3.0 mm body
retains 1.1 mm nominal vertical clearance. Above the battery lead-end
allowance the usable height is 3.3 mm. Above the cell there are no parts.

## Placement

Coordinates are footprint origins in case millimetres. Rotation is
KiCad counter-clockwise. Footprint IDs are in `ara.net`.

| Ref | Schematic value | Case X (mm) | Case Y (mm) | Rotation |
| --- | --- | ---: | ---: | ---: |
| U1 | ESP32-S3-WROOM-1-N16R8 | 30.05 | 0 | 270° |
| MK1 | MMICT5838-00-012 | -41.375 | 0 | 270° |
| J1 | TYPE-C 16PIN 2MD(073) | -18.75 | -12.225 | 180° |
| J2 | S2B-PH-SM4-TB | -19.15 | 8.6 | 180° |
| J3 | FH12A-24S-0.5SH(55) | -27.3 | 0.2 | 270° |
| TP1 | SPK_P | -41.375 | 6.5 | 0° |
| TP2 | SPK_N | -41.375 | -6.5 | 0° |
| SW1 | SKRTLAE010 Power | 8 | 12.55 | 0° |
| SW2 | SKRTLAE010 Talk | -8 | 12.55 | 0° |
| SW3 | SKRTLAE010 Stop | 8 | -12.55 | 180° |
| SW4 | SKRTLAE010 Menu | -8 | -12.55 | 180° |
| R4 | 5.1k 1% | -17.7 | -6.9 | 180° |
| R5 | 5.1k 1% | -20.7 | -6.9 | 180° |
| U2 | TP4056 | -17.4 | -3.22 | 180° |
| R6 | 6.8k 1% | -14.19 | 3 | 0° |
| C18 | 10u / 10V | -15.08 | -6.69 | 180° |
| C19 | 10u / 10V | -22.7 | -5.7 | 180° |
| U3 | MAX17048G+T10 | -12.15 | 11.8 | 90° |
| C20 | 100n X7R | -13.95 | 10.75 | 90° |
| R7 | 4.7k | -13.9 | 8.85 | 90° |
| R8 | 4.7k | -14 | 12.76 | 270° |
| U5 | AP2112K-3.3TRG1 | 1.65 | 11.88 | 0° |
| C21 | 1u / 25V | -1.43 | 10.62 | 180° |
| C22 | 1u / 25V | 4.44 | 10.92 | 90° |
| D4 | MBR0530T1G | 13.33 | 11.3 | 0° |
| D5 | MBR0530T1G | -2.81 | 12.51 | 180° |
| Q2 | Si1308EDL | 17.25 | 11.3 | 0° |
| R9 | 100k | 4.43 | 12.77 | 270° |
| R10 | 100k | 13.8 | 13.1 | 180° |
| R11 | 100k | -3.74 | 10.57 | 0° |
| Y1 | 32.768 kHz X1A0001410001 | 19.67 | -12.05 | 0° |
| C16 | 10p C0G | 20.83 | -10.26 | 0° |
| C17 | 10p C0G | 18.9 | -10.26 | 180° |
| C14 | 10u / 10V | 16 | -10.9 | 180° |
| C15 | 100n X7R | 17 | -12.7 | 90° |
| C13 | 1u / 25V | 14.9 | -12.7 | 90° |
| R3 | 10k | 15.9 | -12.7 | 90° |
| TP3 | MCU_EN | 12.2 | -11.45 | 0° |
| TP4 | BOOT | 20.1 | 11.5 | 0° |
| TP5 | UART0_TX | -0.02 | -11.45 | 0° |
| TP6 | UART0_RX | 3.3 | -11.5 | 0° |
| TP7 | GND | -2.95 | -11.45 | 0° |
| U6 | AP2112K-1.8TRG1 | -35.25 | -10.35 | 0° |
| U7 | SN74AXC2T245RSWR | -41.38 | -3.88 | 90° |
| C23 | 100n X7R | -42 | 3.35 | 0° |
| C26 | 1u / 25V | -36.4 | -12.7 | 180° |
| C27 | 1u / 25V | -34.4 | -12.7 | 0° |
| C28 | 100n X7R | -42 | -1.9 | 180° |
| C29 | 100n X7R | -39.6 | -7.9 | 90° |
| R14 | 100k | -41.5 | -8.3 | 0° |
| U4 | MAX98357AETE+T | -30.9 | -11.35 | 90° |
| C24 | 10u / 10V | -27.95 | -12.15 | 270° |
| C25 | 100n X7R | -25.78 | -9.52 | 180° |
| R12 | 634k 1% | -27.66 | -9.83 | 180° |
| R13 | 100k | -23.3 | -6.9 | 180° |
| L1 | 47uH CKCS4030-47uH/M | -35.08 | 11.42 | 0° |
| Q1 | Si1308EDL | -30.98 | 10.43 | 180° |
| C3 | 4u7 / 25V | -30.95 | 12.38 | 0° |
| D3 | MBR0530T1G | -26.14 | 10.41 | 180° |
| D2 | MBR0530T1G | -34.55 | 7.68 | 180° |
| D1 | MBR0530T1G | -26.14 | 12.78 | 0° |
| R1 | 1M | -28.97 | 12.23 | 270° |
| R2 | 2R2 | -28.97 | 10.3 | 270° |
| C4 | 4u7 / 25V | -38.55 | 8.2 | 180° |
| C2 | 1u / 25V | -14.4 | 1 | 90° |
| C5 | 1u / 25V | -22.7 | -2.61 | 180° |
| C6 | 1u / 25V | -22.75 | -1.03 | 180° |
| C7 | 1u / 25V | -33.8 | -7.06 | 180° |
| C9 | 1u / 25V | -25.72 | -11.13 | 180° |
| C10 | 1u / 25V | -37 | -7.7 | 180° |
| C11 | 1u / 25V | -22.7 | -4.16 | 180° |
| C12 | 1u / 25V | -25.72 | -12.68 | 180° |

### Rev 1 placement changes

The [case stand-ins](../case/README.md#rev-1-board-update) now follow
these rev 1 placements. Update them again after the nRF52840 layout.

- **J1** uses the GCT USB4105-xx-A land pattern assigned by the schematic
  for the SHOU HAN TYPE-C 16PIN 2MD(073). Its origin moves inward
  0.275 mm in Y, from −12.500 to −12.225, to retain the mouth at
  (−18.75, −15.90). The new nominal envelope is 8.94 mm wide,
  3.16 mm high and 7.35 mm deep, versus 8.94 × 3.20 × 7.15 mm in the
  old ghost. Update the USB ghost to x −23.22 to −14.28, y −15.90
  to −8.55 and z 5.74 to 8.90. The existing 9.64 × 3.90 mm wall
  opening covers the new envelope at the same mouth location. A
  supplier drawing specifies a 0.8 mm reference PCB. Verify the
  received part's tab dimensions, stake reach, retention and
  display-side protrusion on the nominal 1.0 mm PCB. The land pattern
  also has four DRC findings at its locating holes.
  [Shou Han product drawing](https://www.ichub.com/rest/portal/general/v3/image/QmdvP3nCU3RTmwhPq3oiNz49Qfb7DGJHrKTmyKG63ae1bL#page=1) ·
  [GCT USB4105](https://gct.co/connector/usb4105)
- **MK1** changes to TDK T5838 with its footprint origin at the acoustic
  port. The origin moves from (−41.375, −0.71) to (−41.375, 0), and
  rotation is now 270°. Keep the Ø1.0 mm bezel port centered there.
  Update the mic ghost and gasket for the 3.5 × 2.65 mm body extending
  x −42.700 to −40.050 and y −1.040 to 2.460. Check the acoustic seal
  around the Ø0.5 mm PCB sound hole with the real microphone.
- **Other case ghosts** should follow U2 (−17.4, −3.22, 180°),
  U3 (−12.15, 11.8, 90°), U4 (−30.9, −11.35, 90°), U5
  (1.65, 11.88, 0°) and L1 (−35.08, 11.42, 0°). L1's nominal
  4 × 4 mm body runs x −37.08 to −33.08, y 9.42 to 13.42.
  D1's 1.8 mm body envelope stops at y 13.68, 0.02 mm inside
  the nominal ledge. Its assembly courtyard extends over the ledge.
  This is a tolerance-sensitive fit.
- **Fixed datums** include all switch actuators, the JST-PH mouth
  and plug reserve, the FH12A mouth facing the slot, the two speaker
  wire pads and the ESP32 module and antenna. Verify the actual folded
  panel tail's contact side before assembly.

### Component groups and remaining area

R4 and R5 are each 1.67 mm from the corresponding CC pad. The charger
and gauge bypasses serve U2 and U3 from adjacent pockets, and the latch
diodes, Q2 and their resistors sit along the SW1 and U5 edge strip.
U7 and its bypasses flank MK1 on the bottom-end rail. U6 is across the
slot near its −Y end. Amplifier U4 stays near the speaker pads.

Y1 and its two load caps occupy the nearest usable strip to U1 IO15/16
outside the antenna keep-out. Crystal-pad straight-line distances
to their module pads are about 6.4 and 7.5 mm. U1's 3.3 V and EN pins
lie farther down the antenna-side pad row. The same keep-out limits
C14/C15 and the EN network to roughly 17–18 mm straight-line distance.
The module-side bypass and RTC routes need electrical review.

The bare board area is **2,274.3 mm²**. The 0.1 mm raster has
**181.0 mm²** of free placement area after the courtyards, rule areas,
cut-outs and ledges, including **158.2 mm²** outside the speaker
footprint. Much of it is distributed along the battery edges and
the bottom-end rail. The estimate measures remaining surface area,
with the 9.9 mm tall-part bay still occupied by the fixed JST-PH and
USB-C assembly envelopes.

## Display boost circuit

From the GDEY0213B74 specification, section 12 *Reference Circuit*
(page 29, a drawing; read from a render of it). Designators are the
specification's own; it has no C1 and no C8. Ten capacitors, not seven:
C2, C4 and C11 are in the drawing as well.

| Ref | Value         | Between                                           |
| --- | ------------- | ------------------------------------------------- |
| C4  | 4.7 µF / 25 V | `+3V3` (L1's input side) and `GND`                |
| L1  | 47 µH, 500 mA | `+3V3` and `EPD_SW`                               |
| Q1  | Si1308EDL     | drain `EPD_SW`, gate `EPD_GDR`, source `EPD_RESE` |
| R1  | 1 MΩ          | `EPD_GDR` and `GND`                               |
| R2  | 2.2 Ω         | `EPD_RESE` and `GND`                              |
| D3  | MBR0530       | anode `EPD_SW`, cathode `EPD_PREVGH`              |
| C5  | 1 µF / 25 V   | `EPD_PREVGH` and `GND`                            |
| C3  | 4.7 µF / 25 V | `EPD_SW` and `EPD_CP`                             |
| D2  | MBR0530       | anode `EPD_CP`, cathode `GND`                     |
| D1  | MBR0530       | cathode `EPD_CP`, anode `EPD_PREVGL`              |
| C11 | 1 µF / 25 V   | `EPD_PREVGL` and `GND`                            |
| C2  | 1 µF / 25 V   | `EPD_VSH2` and `GND`                              |
| C9  | 1 µF / 25 V   | `EPD_VSH1` and `GND`                              |
| C10 | 1 µF / 25 V   | `EPD_VSL` and `GND`                               |
| C12 | 1 µF / 25 V   | `EPD_VCOM` and `GND`                              |
| C7  | 1 µF / 25 V   | `EPD_VDD` and `GND`                               |
| C6  | 1 µF / 25 V   | `+3V3` (VCI) and `GND`                            |

Panel pins, and the J3 pad each lands on. J3 is turned so that its pad 1
is at −Y; the panel's pin 1 is at +Y (left, seen from the front; the fold
does not change that). FPC pin n is therefore on J3 pad 25 − n:

| FPC pin | Name       | Net                               | J3 pad |
| ------- | ---------- | --------------------------------- | ------ |
| 1, 4    | NC         | —                                 | 24, 21 |
| 2       | GDR        | `EPD_GDR`                         | 23     |
| 3       | RESE       | `EPD_RESE`                        | 22     |
| 5       | VSH2       | `EPD_VSH2`                        | 20     |
| 6, 7    | TSCL, TSDA | — (open in the reference circuit) | 19, 18 |
| 8       | BS         | `GND` (4-wire SPI)                | 17     |
| 9       | BUSY       | `EPD_BUSY`                        | 16     |
| 10      | RES#       | `EPD_RST`                         | 15     |
| 11      | D/C#       | `EPD_DC`                          | 14     |
| 12      | CS#        | `EPD_CS`                          | 13     |
| 13      | SCL        | `EPD_SCK`                         | 12     |
| 14      | SDA        | `EPD_MOSI`                        | 11     |
| 15, 16  | VDDIO, VCI | `+3V3`                            | 10, 9  |
| 17      | VSS        | `GND`                             | 8      |
| 18      | VDD        | `EPD_VDD`                         | 7      |
| 19      | VPP        | — (open in the reference circuit) | 6      |
| 20      | VSH1       | `EPD_VSH1`                        | 5      |
| 21      | VGH        | `EPD_PREVGH`                      | 4      |
| 22      | VSL        | `EPD_VSL`                         | 3      |
| 23      | VGL        | `EPD_PREVGL`                      | 2      |
| 24      | VCOM       | `EPD_VCOM`                        | 1      |

L1, Q1, C3 and D3 cluster at the +Y end of J3. The four `EPD_SW`
pad centers span **6.03 mm** at most, compared with about 20 mm in the
earlier placement. L1's switch pad and Q1's drain are about 2.1 mm
apart. C4 feeds L1 from its other side and D1/D2/C3 form the charge-pump
group. C2 is across the JST plug corridor, about 11.3 mm from its
J3 pad. These are geometry measurements. The routed loop area and
switch-node waveform still need validation.

## Routing

`route.py` reads the generated KiCad board, exports Specctra geometry and
nets, runs Freerouting 2.6.0 with Java 25, and imports the SES as KiCad
tracks and vias. The DSN models the FPC slot, post openings and
footprint drill obstacles. Its copper keep-outs include the antenna
strips on all four layers. The two protected U7 data escapes give the
translator a path off the narrow rail beside the slot. Protected USB
routes join the reversible J1 contacts and keep the long run paired
on In2.Cu at 0.30 mm centre spacing. Protected RTC routes keep the two
crystal nets local, and the protected boost switch node stays on F.Cu.
KiCad checks the imported copper against the original board rules.

F.Cu, In2.Cu and B.Cu carry signals and power. In1.Cu is reserved for a
solid GND zone. Freerouting connects GND as tracks too, so connectivity
can be checked before filling. The plane ties into plated ground pads
and ground vias after refill. KiCad 10.0.6 fills the zone in
`pcb drc --refill-zones` and in the SVG export with `--check-zones`.
The board source stores the editable zone outline. Add `--save-board`
to a refill DRC run to persist the filled polygons.

| Rule or net | Routing setting (mm) |
| --- | ---: |
| Signal track nominal / KiCad minimum | 0.16 / 0.09 |
| VBAT and +3V3 nominal, sized for approximately 0.5 A peaks | 0.35 |
| VBUS nominal, charger input | 0.22 |
| +1V8 nominal, microphone and level translator | 0.20 |
| EPD_SW, local F.Cu switch node | 0.26 |
| DSN nominal clearance / copper-to-edge target | 0.105 / 0.205 |
| Through via copper diameter / drill / radial annulus | 0.45 / 0.20 / 0.125 |

Freerouting can neck down in tight areas. The importer enforces the
project's 0.09 mm minimum and KiCad rechecks clearance. The selected
via dimensions meet the JLCPCB multilayer capability minima above.
The 0.20 mm drill requires the small-drill selection in the fab order.

The board has **794 track segments** (472 on F.Cu, 236 on In2.Cu and
86 on B.Cu) and **111 through vias**, including 5 GND vias. VBAT necks
down to 0.2498 mm locally. The two crystal nets contain 10.83 mm and
11.01 mm of trace respectively, including the load-cap branches. The
EPD_SW branch tree totals 9.31 mm and uses no vias. The USB nets contain
41.68 mm and 42.96 mm of trace, including the J1 contact branches.
Those USB totals measure copper, and the branches must be accounted
for when checking end-to-end skew.

The filled and unfilled runs used `--severity-all --schematic-parity`.
Both produced these report counts verbatim.

```
** Found 23 DRC violations **
** Found 0 unconnected pads **
** Found 0 Footprint errors **
```

| Count | Check | Finding |
| ---: | --- | --- |
| 8 | `hole_clearance` | SW1–SW4 pad 1 to locating NPTH, 0.0993 mm against 0.20 mm |
| 8 | `hole_clearance` | SW1–SW4 MP pad to locating NPTH, 0.1500 mm against 0.20 mm |
| 4 | `hole_clearance` | J1 GND contacts to locating NPTH, 0.1944 mm against 0.20 mm |
| 2 | `silk_edge_clearance` | U1 library silkscreen extends past the antenna-end edge |
| 1 | `silk_overlap` | D1 and R1 markings are close at the edge of the boost cluster |

The report has zero track-width, copper-spacing and track-to-edge errors.
All 20 errors are internal to the library land patterns. They are
visible in the report and need footprint work or fab disposition before
release. The U1 0.20 mm exposed-pad drills pass the selected capability
limit. They require a small-drill selection in the fab order.

The rev 1 review list below records the checks identified for this layout.

- **Crystal.** Check both RTC paths, local load-cap ground return,
  parasitic capacitance and startup. Inspect the module bypass paths separately.
- **Display boost.** Review the L1/Q1/D3/C3 switch-node copper and the
  high-di/dt loop through R2 and C4. Check switch-node ringing and boost rail waveforms.
- **USB.** Verify the J1 stubs, via launches, end-to-end skew and differential
  impedance against the ordered stackup. Check the return path at both layer transitions.
- **Antenna.** Compare all-layer copper and enclosure metal and battery
  positions against Espressif's WROOM antenna guidance. Check RF performance in the case.
- **Return paths and power.** Inspect the filled plane around the slot,
  post openings and via antipads. Verify stitching near USB and other layer
  changes. Check rail drop and temperature at the power neck-downs, especially
  on the 0.5 oz inner layer and under concurrent radio and amplifier peaks.

## Rev 1 fit and bench questions

- The battery and panel dimensions were [measured on 2026-12-16](../case/README.md#rev-1-board-update).
  Check JST lead bend, cable polarity and plug access. The PCB-to-display
  gap depends on PCB and foam compression tolerances and on the USB stakes.
- The minimum nominal D1-to-ledge gap is 0.02 mm. Check the enclosure
  tolerance there, along with J1's inward shell depth and plug seating,
  and the microphone gasket and fold into J3. The routed FPC slot will
  have corner radii.
- USB, both audio links, the U1 RTC crystal and bypass, power-latch
  behavior, charger heat, and the display boost network including its
  25 V capacitor bias derating still need bench validation.
