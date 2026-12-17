# ARA pendant PCB rev 2

The board uses the Raytac MDBT50Q-1MV2 on a 79.95 × 29.3 mm, 1.0 mm four-layer PCB. The top-side JLCPCB assembly places 67 parts. Hand-fit the Raytac, the T5838 and the J2 battery header for a total of 70. Seven bare pads serve speaker and SWD connections. Rev 1 used ESP32-S3 and is available at Git revision `c674632`.

[KiCad project](kicad/ara.kicad_pro) · [Schematic and pin assignments](SCHEMATIC.md) · [Placement SVG](kicad/ara_floorplan.svg) · [Copper SVG](kicad/ara_copper.svg) · [Fabrication and assembly](jlcpcb/README.md) · [Case](../case/README.md)

## Mechanical datums

Board X/Y equals case X/Y plus (100, 100) mm. In this view +X points toward the antenna and J1 opens on the −Y edge. KiCad F.Cu faces the back shell and B.Cu faces the display.

| Feature | Case coordinates (mm) |
| --- | --- |
| Outline | X −43.15…+36.80, Y −14.65…+14.65 |
| Display FPC slot | X −39.60…−36.90, Y −6.80…+7.20, 2.7 × 14 mm |
| Bezel post holes | (−39.90, ±11.50), Ø4.4 mm |
| J1 USB | Footprint origin (−18.75, −12.225), shell mouth toward −Y |
| J2 battery | (−19.15, 8.60), contact 1 positive |
| J3 display | (−27.30, 0.20), mouth toward slot |
| SW1, SW2, SW3, SW4 | (8, 12.55), (−8, 12.55), (8, −12.55), (−8, −12.55) |
| MK1 acoustic port | (−41.375, 0), Ø0.5 mm NPTH, aligned with the rev 1 chimney |
| SWD TP3–TP7 | X 20.50, 23.04, 25.58, 28.12, 30.66 at Y 10.30 on B.Cu |

The keyed mechanical datums above retain the rev 1 outline, slot, bezel posts, connectors, button actuators and microphone port. B.Cu probe pads are 1.5 mm square and accessible before installing the display. They are ordered SWDIO, SWDCLK, nRESET, VTref and GND in increasing case X. The opposite-side view reverses the order on screen. PLA/PETG case stand-ins still describe rev 1. The generator checks the placements against the rev 1 case’s physical envelopes, including the battery, FPC tail, JST plug and ledges. Physical fit and rework access are pending.

J1 keeps the rev 1 USB4105-derived copper and locator geometry except that the four coincident ground contact shapes are shortened 0.05 mm at the ends closest to the locating holes. SW1–SW4 keep the SKRTLAE010 land pattern’s pin numbering, locating holes and actuator positions, with 0.16 mm trimmed from the peg-facing side of each outer contact land and 0.07 mm trimmed from the peg-facing edge of each mounting land. Both use project-local footprints so the retained hole sizes, positions and pad changes are reproducible. J3 retains the Hirose FH12 top-contact land pattern with board pad 25 minus the display FPC pin.

### Antenna

The 10.5 × 15.5 mm Raytac module is centred at (29.05, 0), rotation 270°, chip antenna toward +X. It uses the stock KiCad `RF_Module:Raytac_MDBT50Q` land pattern of 61 lands at 0.60 × 0.40 mm. The generator trims the two overhanging silkscreen corners. An all-layer rule area covers X 33.05…36.80 for the full 29.3 mm board width. The module tip is flush at X 36.80. The strip excludes tracks, pads, vias and pours. [Raytac vK, §§2.2–2.3](https://cdn.sparkfun.com/assets/4/7/4/3/8/_nRF52840__MDBT50Q-1MV2___MDBT50Q-P1MV2_Ver.K_spec.pdf)

From the start of that strip, the conservative plan-view X separation to the nearest metal-bearing part is 11.25 mm to the display stack (ends at X 21.80), 16.25 mm to the battery (X 16.80) and 56.65 mm to the speaker (X −23.60). The plastic cavity end wall is 6.60 mm ahead of the module tip at X 43.40. The display ends 11.25 mm behind the Raytac strip. The case README’s 15 mm 3D clearance was measured for the rev 1 ESP32-S3. Check assembled-device RF performance with the actual materials and wear orientation.

### Placement changes from rev 1

R3 and the ESP32 EN timing capacitor were removed. Ref C13 now denotes a USB VBUS bypass. TP3–TP7 replaced EN, BOOT and UART with the bottom-side SWD row. MK1 remains on 1.8 V with U6/U7, and U8 translates WAKE and THSEL. The board and case coordinates below use the same handedness.

| Ref | Rev 1 (X, Y, °) | Rev 2 (X, Y, °) |
| --- | --- | --- |
| C13 | (14.9, -12.7, 90) | (19.95, 5.35, 90) |
| C14 | (16, -10.9, 180) | (19.95, 2.82, 90) |
| C15 | (17, -12.7, 90) | (20.1, 0.3, 90) |
| C16 | (20.83, -10.26, 0) | (17.45, -4.65, 90) |
| C17 | (18.9, -10.26, 180) | (17.45, -1.35, 270) |
| C23 | (-42, 3.35, 0) | (-40.14, -2.22, 90) |
| C30 | — | (-42.63, 9.35, 90) |
| C31 | — | (-42.63, 11.3, 90) |
| R3 | (15.9, -12.7, 90) | — |
| R14 | (-41.5, -8.3, 0) | (24, -7.5, 90) |
| R15 | — | (22, -7.5, 90) |
| R16 | — | (22.88, 7, 90) |
| R17 | — | (24, 7, 90) |
| TP1 | (-41.375, 6.5, 0) | (-41.375, 7.1, 0) |
| TP2 | (-41.375, -6.5, 0) | (-41.375, -7.25, 0) |
| TP3 | (12.2, -11.45, 0) | (20.5, 10.3, 0) |
| TP4 | (20.1, 11.5, 0) | (23.04, 10.3, 0) |
| TP5 | (-0.02, -11.45, 0) | (25.58, 10.3, 0) |
| TP6 | (3.3, -11.5, 0) | (28.12, 10.3, 0) |
| TP7 | (-2.95, -11.45, 0) | (30.66, 10.3, 0) |
| U1 | (30.05, 0, 270) | (29.05, 0, 270) |
| U7 | (-41.38, -3.88, 90) | (-41.38, -4.56, 90) |
| U8 | — | (-41.35, 4.05, 270) |
| Y1 | (19.67, -12.05, 0) | (19.55, -3, 90) |

## Full placement

Coordinates are case millimetres. Angles are KiCad counterclockwise.

| Ref | Footprint value | X | Y | Rotation | PCB side |
| --- | --- | ---: | ---: | ---: | --- |
| C2 | 1u / 25V | -14.400 | 1.000 | 90° | F.Cu |
| C3 | 4u7 / 25V | -30.950 | 12.380 | 0° | F.Cu |
| C4 | 4u7 / 25V | -38.550 | 8.200 | 180° | F.Cu |
| C5 | 1u / 25V | -22.700 | -2.610 | 180° | F.Cu |
| C6 | 1u / 25V | -22.750 | -1.030 | 180° | F.Cu |
| C7 | 1u / 25V | -33.800 | -7.060 | 180° | F.Cu |
| C9 | 1u / 25V | -25.720 | -11.130 | 180° | F.Cu |
| C10 | 1u / 25V | -37.000 | -7.700 | 180° | F.Cu |
| C11 | 1u / 25V | -22.700 | -4.160 | 180° | F.Cu |
| C12 | 1u / 25V | -25.720 | -12.680 | 180° | F.Cu |
| C13 | 100n X7R | 19.950 | 5.350 | 90° | F.Cu |
| C14 | 10u / 10V | 19.950 | 2.820 | 90° | F.Cu |
| C15 | 100n X7R | 20.100 | 0.300 | 90° | F.Cu |
| C16 | 9.1p C0G | 17.450 | -4.650 | 90° | F.Cu |
| C17 | 9.1p C0G | 17.450 | -1.350 | 270° | F.Cu |
| C18 | 10u / 10V | -15.080 | -6.690 | 180° | F.Cu |
| C19 | 10u / 10V | -22.700 | -5.700 | 180° | F.Cu |
| C20 | 100n X7R | -13.950 | 10.750 | 90° | F.Cu |
| C21 | 1u / 25V | -1.430 | 10.620 | 180° | F.Cu |
| C22 | 1u / 25V | 4.440 | 10.920 | 90° | F.Cu |
| C23 | 100n X7R | -40.140 | -2.220 | 90° | F.Cu |
| C24 | 10u / 10V | -27.950 | -12.150 | 270° | F.Cu |
| C25 | 100n X7R | -25.780 | -9.520 | 180° | F.Cu |
| C26 | 1u / 25V | -36.400 | -12.700 | 180° | F.Cu |
| C27 | 1u / 25V | -34.400 | -12.700 | 0° | F.Cu |
| C28 | 100n X7R | -42.000 | -1.900 | 180° | F.Cu |
| C29 | 100n X7R | -39.600 | -7.900 | 90° | F.Cu |
| C30 | 100n X7R | -42.630 | 9.350 | 90° | F.Cu |
| C31 | 100n X7R | -42.630 | 11.300 | 90° | F.Cu |
| D1 | MBR0530T1G | -26.140 | 12.780 | 0° | F.Cu |
| D2 | MBR0530T1G | -34.550 | 7.680 | 180° | F.Cu |
| D3 | MBR0530T1G | -26.140 | 10.410 | 180° | F.Cu |
| D4 | MBR0530T1G | 13.330 | 11.300 | 0° | F.Cu |
| D5 | MBR0530T1G | -2.810 | 12.510 | 180° | F.Cu |
| J1 | TYPE-C 16PIN 2MD(073) | -18.750 | -12.225 | 180° | F.Cu |
| J2 | S2B-PH-SM4-TB | -19.150 | 8.600 | 180° | F.Cu |
| J3 | FH12A-24S-0.5SH(55) | -27.300 | 0.200 | 270° | F.Cu |
| L1 | 47uH CKCS4030-47uH/M | -35.080 | 11.420 | 0° | F.Cu |
| MK1 | MMICT5838-00-012 | -41.375 | 0.000 | 270° | F.Cu |
| Q1 | Si1308EDL | -30.980 | 10.430 | 180° | F.Cu |
| Q2 | Si1308EDL | 17.250 | 11.300 | 0° | F.Cu |
| R1 | 1M | -28.970 | 12.230 | 270° | F.Cu |
| R2 | 2R2 | -28.970 | 10.300 | 270° | F.Cu |
| R4 | 5.1k 1% | -17.700 | -6.900 | 180° | F.Cu |
| R5 | 5.1k 1% | -20.700 | -6.900 | 180° | F.Cu |
| R6 | 6.8k 1% | -14.190 | 3.000 | 0° | F.Cu |
| R7 | 4.7k | -13.900 | 8.850 | 90° | F.Cu |
| R8 | 4.7k | -14.000 | 12.760 | 270° | F.Cu |
| R9 | 100k | 4.430 | 12.770 | 270° | F.Cu |
| R10 | 100k | 13.800 | 13.100 | 180° | F.Cu |
| R11 | 100k | -3.740 | 10.570 | 0° | F.Cu |
| R12 | 634k 1% | -27.660 | -9.830 | 180° | F.Cu |
| R13 | 100k | -23.300 | -6.900 | 180° | F.Cu |
| R14 | 100k | 24.000 | -7.500 | 90° | F.Cu |
| R15 | 100k | 22.000 | -7.500 | 90° | F.Cu |
| R16 | 27R | 22.880 | 7.000 | 90° | F.Cu |
| R17 | 27R | 24.000 | 7.000 | 90° | F.Cu |
| SW1 | SKRTLAE010 Power | 8.000 | 12.550 | 0° | F.Cu |
| SW2 | SKRTLAE010 Talk | -8.000 | 12.550 | 0° | F.Cu |
| SW3 | SKRTLAE010 Stop | 8.000 | -12.550 | 180° | F.Cu |
| SW4 | SKRTLAE010 Menu | -8.000 | -12.550 | 180° | F.Cu |
| TP1 | SPK_P | -41.375 | 7.100 | 0° | F.Cu |
| TP2 | SPK_N | -41.375 | -7.250 | 0° | F.Cu |
| TP3 | SWDIO | 20.500 | 10.300 | 0° | B.Cu |
| TP4 | SWDCLK | 23.040 | 10.300 | 0° | B.Cu |
| TP5 | nRESET | 25.580 | 10.300 | 0° | B.Cu |
| TP6 | +3V3 | 28.120 | 10.300 | 0° | B.Cu |
| TP7 | GND | 30.660 | 10.300 | 0° | B.Cu |
| U1 | MDBT50Q-1MV2 | 29.050 | 0.000 | 270° | F.Cu |
| U2 | TP4056 | -17.400 | -3.220 | 180° | F.Cu |
| U3 | MAX17048G+T10 | -12.150 | 11.800 | 90° | F.Cu |
| U4 | MAX98357AETE+T | -30.900 | -11.350 | 90° | F.Cu |
| U5 | AP2112K-3.3TRG1 | 1.650 | 11.880 | 0° | F.Cu |
| U6 | AP2112K-1.8TRG1 | -35.250 | -10.350 | 0° | F.Cu |
| U7 | SN74AXC2T245RSWR | -41.380 | -4.560 | 90° | F.Cu |
| U8 | SN74AXC2T245RSWR | -41.350 | 4.050 | 270° | F.Cu |
| Y1 | 32.768 kHz X1A0001410001 | 19.550 | -3.000 | 90° | F.Cu |

## Regenerate and verify

Run in `models/pcb/kicad/`. The scripts use the system KiCad libraries and expect Freerouting 2.6.0 at `~/.local/share/freerouting/freerouting-2.6.0.jar` with Java 25.

```sh
python3 gen_schematic.py
kicad-cli sch erc --severity-all --output erc_report.txt ara.kicad_sch
kicad-cli sch export netlist --output ara.net ara.kicad_sch
sed -i -E 's#\(source ".*/ara.kicad_sch"\)#(source "ara.kicad_sch")#' ara.net
python3 gen_floorplan.py
python3 route.py --passes 24
kicad-cli pcb drc --severity-all --schematic-parity --refill-zones --save-board --output drc_report.txt ara.kicad_pcb
kicad-cli pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet --check-zones --layers Edge.Cuts,F.Cu,In1.Cu,In2.Cu,B.Cu --output ara_copper.svg ara.kicad_pcb
kicad-cli pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet --layers Edge.Cuts,F.Cu,F.Fab,F.CrtYd,Dwgs.User,Cmts.User --output ara_floorplan.svg ara.kicad_pcb
python3 export_jlcpcb.py
```

Routing uses F.Cu, In2.Cu and B.Cu for 929 segments and 135 plated vias (0.45 mm land, 0.20 mm drill). In1.Cu is reserved for the ground plane. The protected routes include the USB pair and both connector orientations, the direct F.Cu crystal branches, the display boost switching node and the microphone escapes beside the panel slot. Crystal branch trees are 4.92 and 4.75 mm on F.Cu. USB uses a coupled In2.Cu trunk with 0.30 mm centre spacing through the longest horizontal section. USB impedance, eye and enumeration are unverified on hardware.

KiCad 10.0.6 ERC reported zero errors and one warning for the grounded MAX98357A exposed pad. DRC reported zero errors, zero unconnected pads and zero parity issues. The full report has two warnings for the shortened U1 silkscreen relative to its library and for the adjacent R1/D1 silk outlines. [ERC](kicad/erc_report.txt) · [DRC](kicad/drc_report.txt)
