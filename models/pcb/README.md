# ARA pendant PCB rev 2.1

The board uses the Raytac MDBT50Q-1MV2 on a 79.95 × 29.3 mm, 1.0 mm four-layer PCB. The top-side JLCPCB assembly places 67 parts. Hand-fit the Raytac, the T5838 and the J2 battery header for a total of 70. Seven bare pads serve speaker and SWD connections. Rev 1 used ESP32-S3 and is available at Git revision `c674632`.

[KiCad project](kicad/ara.kicad_pro) · [Schematic and pin assignments](SCHEMATIC.md) · [Placement SVG](kicad/ara_floorplan.svg) · [Copper SVG](kicad/ara_copper.svg) · [Fabrication and assembly](jlcpcb/README.md) · [Case](../case/README.md)

## Mechanical datums

Board X/Y equals case X/Y plus (97.5, 100) mm. In this view +X points toward the antenna and J1 opens on the −Y edge. KiCad F.Cu faces the back shell and B.Cu faces the display.

| Feature | Case coordinates (mm) |
| --- | --- |
| Outline | X −40.65…+39.30, Y −14.65…+14.65 |
| Display FPC slot | X −37.10…−34.40, Y −6.80…+7.20, 2.7 × 14 mm |
| Bezel post holes | (−37.40, ±10.50), Ø4.4 mm |
| J1 USB | Footprint origin (−16.25, −12.225), shell mouth toward −Y |
| J2 battery | (−16.65, 8.60), contact 1 positive |
| J3 display | (−24.80, 0.20), mouth toward slot |
| SW1, SW2, SW3, SW4 | (8, 12.55), (−8, 12.55), (8, −12.55), (−8, −12.55) |
| MK1 acoustic port | (−38.875, 0), Ø0.5 mm NPTH, aligned with the rev 1 chimney |
| SWD TP3–TP7 | X 23.00, 25.54, 28.08, 30.62, 33.16 at Y 10.30 on B.Cu |

Rev 2.1 brings the +X cavity wall in by 5 mm and shifts the case centre by 2.5 mm in board X. The bezel post holes move inward by 1 mm in Y and the switches move by −2.5 mm in board X. Each Ø6.0 mm heat-set insert boss stops 1.8 mm below F.Cu. The dashed Ø6.6 mm circles mark the placement exclusion for F.Cu parts taller than 1.5 mm. Shorter parts retain the hole clearance. The PCB generator checks these envelopes along with the battery, speaker, FPC tail, JST plug and ledges. Physical fit and rework access are pending. The existing case model documents the earlier geometry.

The board outline, slot, connectors, module, microphone port and SWD row retain their board coordinates. The B.Cu probe pads are 1.5 mm square and accessible before installing the display. They are ordered SWDIO, SWDCLK, nRESET, VTref and GND in increasing case X. The opposite-side view reverses the order on screen.

J1 keeps the rev 1 USB4105-derived copper and locator geometry except that the four coincident ground contact shapes are shortened 0.05 mm at the ends closest to the locating holes. SW1–SW4 keep the SKRTLAE010 land pattern’s pin numbering, locating holes and actuator positions, with 0.16 mm trimmed from the peg-facing side of each outer contact land and 0.07 mm trimmed from the peg-facing edge of each mounting land. Both use project-local footprints so the retained hole sizes, positions and pad changes are reproducible. The switch courtyards are narrowed to leave room beside SW2. The project-local U3 footprint moves the pin-1 silkscreen triangle clear of the SW2 locating hole. J3 retains the Hirose FH12 top-contact land pattern with board pad 25 minus the display FPC pin.

### Antenna

The 10.5 × 15.5 mm Raytac module is centred at (31.55, 0), rotation 270°, chip antenna toward +X. The project-local footprint uses the KiCad Raytac land pattern with 61 lands at 0.60 × 0.40 mm and trims the two overhanging silkscreen corners. An all-layer rule area covers X 35.55…39.30 for the full 29.3 mm board width. The module tip is flush at X 39.30. The strip excludes tracks, pads, vias and pours. [Raytac vK, §§2.2–2.3](https://cdn.sparkfun.com/assets/4/7/4/3/8/_nRF52840__MDBT50Q-1MV2___MDBT50Q-P1MV2_Ver.K_spec.pdf)

From the start of that strip, the conservative plan-view X separation to the nearest metal-bearing part is 11.25 mm to the display stack (ends at X 24.30), 16.25 mm to the battery (X 19.30) and 56.65 mm to the speaker (X −21.10). The plastic cavity end wall is at X 40.90, leaving 1.60 mm beyond the board and module tip for the snap hooks. The case README’s 15 mm 3D clearance was measured for the rev 1 ESP32-S3. Check assembled-device RF performance with the actual materials and wear orientation.

### Placement changes from rev 1

R3 and the ESP32 EN timing capacitor were removed. Ref C13 now denotes a USB VBUS bypass. TP3–TP7 replaced EN, BOOT and UART with the bottom-side SWD row. MK1 remains on 1.8 V with U6/U7, and U8 translates WAKE and THSEL. Both columns below use the rev 2.1 case datum for comparison.

| Ref | Rev 1 (X, Y, °) | Rev 2.1 (X, Y, °) |
| --- | --- | --- |
| C13 | (17.4, -12.7, 90) | (22.45, 5.35, 90) |
| C14 | (18.5, -10.9, 180) | (22.45, 2.82, 90) |
| C15 | (19.5, -12.7, 90) | (22.6, 0.3, 90) |
| C16 | (23.33, -10.26, 0) | (19.95, -4.65, 90) |
| C17 | (21.4, -10.26, 180) | (19.95, -1.35, 270) |
| C23 | (-39.5, 3.35, 0) | (-37.64, -2.22, 90) |
| C30 | — | (-40.13, 9.35, 90) |
| C31 | — | (-40.13, 11.3, 90) |
| R3 | (18.4, -12.7, 90) | — |
| R14 | (-39, -8.3, 0) | (26.5, -7.5, 90) |
| R15 | — | (24.5, -7.5, 90) |
| R16 | — | (25.38, 7, 90) |
| R17 | — | (26.5, 7, 90) |
| TP1 | (-38.875, 6.5, 0) | (-38.875, 7.1, 0) |
| TP2 | (-38.875, -6.5, 0) | (-39.4, -7.25, 0) |
| TP3 | (14.7, -11.45, 0) | (23, 10.3, 0) |
| TP4 | (22.6, 11.5, 0) | (25.54, 10.3, 0) |
| TP5 | (2.48, -11.45, 0) | (28.08, 10.3, 0) |
| TP6 | (5.8, -11.5, 0) | (30.62, 10.3, 0) |
| TP7 | (-0.45, -11.45, 0) | (33.16, 10.3, 0) |
| U1 | (32.55, 0, 270) | (31.55, 0, 270) |
| U7 | (-38.88, -3.88, 90) | (-38.88, -4.56, 90) |
| U8 | — | (-38.85, 4.05, 270) |
| Y1 | (22.17, -12.05, 0) | (22.05, -3, 90) |

## Full placement

L1, Q1, C3 and D1 shift to clear the insert boss and preserve the direct switching-node route. R1 and R2 move within the boost area. C4 sits by the ledge beside L1 and connects to it directly on F.Cu. Display boost startup, ripple and assembled ledge fit remain unverified.

Coordinates are case millimetres. Angles are KiCad counterclockwise.

| Ref | Footprint value | X | Y | Rotation | PCB side |
| --- | --- | ---: | ---: | ---: | --- |
| C2 | 1u / 25V | -11.900 | 1.000 | 90° | F.Cu |
| C3 | 4u7 / 25V | -27.440 | 12.380 | 0° | F.Cu |
| C4 | 4u7 / 25V | -35.510 | 13.220 | 180° | F.Cu |
| C5 | 1u / 25V | -20.200 | -2.610 | 180° | F.Cu |
| C6 | 1u / 25V | -20.250 | -1.030 | 180° | F.Cu |
| C7 | 1u / 25V | -31.300 | -7.060 | 180° | F.Cu |
| C9 | 1u / 25V | -23.220 | -11.130 | 180° | F.Cu |
| C10 | 1u / 25V | -34.500 | -7.700 | 180° | F.Cu |
| C11 | 1u / 25V | -20.200 | -4.160 | 180° | F.Cu |
| C12 | 1u / 25V | -23.220 | -12.680 | 180° | F.Cu |
| C13 | 100n X7R | 22.450 | 5.350 | 90° | F.Cu |
| C14 | 10u / 10V | 22.450 | 2.820 | 90° | F.Cu |
| C15 | 100n X7R | 22.600 | 0.300 | 90° | F.Cu |
| C16 | 9.1p C0G | 19.950 | -4.650 | 90° | F.Cu |
| C17 | 9.1p C0G | 19.950 | -1.350 | 270° | F.Cu |
| C18 | 10u / 10V | -12.580 | -6.690 | 180° | F.Cu |
| C19 | 10u / 10V | -20.200 | -5.700 | 180° | F.Cu |
| C20 | 100n X7R | -2.280 | 10.920 | 90° | F.Cu |
| C21 | 1u / 25V | -0.550 | 11.510 | 180° | F.Cu |
| C22 | 1u / 25V | -2.380 | 12.750 | 90° | F.Cu |
| C23 | 100n X7R | -37.640 | -2.220 | 90° | F.Cu |
| C24 | 10u / 10V | -25.450 | -12.150 | 270° | F.Cu |
| C25 | 100n X7R | -23.280 | -9.520 | 180° | F.Cu |
| C26 | 1u / 25V | -33.900 | -12.700 | 180° | F.Cu |
| C27 | 1u / 25V | -31.900 | -12.700 | 0° | F.Cu |
| C28 | 100n X7R | -39.500 | -1.900 | 180° | F.Cu |
| C29 | 100n X7R | -37.630 | -7.330 | 90° | F.Cu |
| C30 | 100n X7R | -40.130 | 9.350 | 90° | F.Cu |
| C31 | 100n X7R | -40.130 | 11.300 | 90° | F.Cu |
| D1 | MBR0530T1G | -23.600 | 12.780 | 0° | F.Cu |
| D2 | MBR0530T1G | -32.050 | 7.680 | 180° | F.Cu |
| D3 | MBR0530T1G | -23.640 | 10.410 | 180° | F.Cu |
| D4 | MBR0530T1G | 15.830 | 11.300 | 0° | F.Cu |
| D5 | MBR0530T1G | 1.500 | -12.000 | 180° | F.Cu |
| J1 | TYPE-C 16PIN 2MD(073) | -16.250 | -12.225 | 180° | F.Cu |
| J2 | S2B-PH-SM4-TB | -16.650 | 8.600 | 180° | F.Cu |
| J3 | FH12A-24S-0.5SH(55) | -24.800 | 0.200 | 270° | F.Cu |
| L1 | 47uH CKCS4030-47uH/M | -31.470 | 11.510 | 0° | F.Cu |
| MK1 | MMICT5838-00-012 | -38.875 | 0.000 | 270° | F.Cu |
| Q1 | Si1308EDL | -27.460 | 10.430 | 180° | F.Cu |
| Q2 | Si1308EDL | 19.750 | 11.300 | 0° | F.Cu |
| R1 | 1M | -36.350 | 7.750 | 0° | F.Cu |
| R2 | 2R2 | -34.900 | 8.270 | 90° | F.Cu |
| R4 | 5.1k 1% | -15.200 | -6.900 | 180° | F.Cu |
| R5 | 5.1k 1% | -18.200 | -6.900 | 180° | F.Cu |
| R6 | 6.8k 1% | -11.690 | 3.000 | 0° | F.Cu |
| R7 | 4.7k | -11.400 | 8.850 | 90° | F.Cu |
| R8 | 4.7k | -11.450 | 6.900 | 270° | F.Cu |
| R9 | 100k | -0.570 | 12.530 | 180° | F.Cu |
| R10 | 100k | 16.300 | 13.100 | 180° | F.Cu |
| R11 | 100k | -0.750 | 10.530 | 0° | F.Cu |
| R12 | 634k 1% | -25.160 | -9.830 | 180° | F.Cu |
| R13 | 100k | -20.800 | -6.900 | 180° | F.Cu |
| R14 | 100k | 26.500 | -7.500 | 90° | F.Cu |
| R15 | 100k | 24.500 | -7.500 | 90° | F.Cu |
| R16 | 27R | 25.380 | 7.000 | 90° | F.Cu |
| R17 | 27R | 26.500 | 7.000 | 90° | F.Cu |
| SW1 | SKRTLAE010 Power | 8.000 | 12.550 | 0° | F.Cu |
| SW2 | SKRTLAE010 Talk | -8.000 | 12.550 | 0° | F.Cu |
| SW3 | SKRTLAE010 Stop | 8.000 | -12.550 | 180° | F.Cu |
| SW4 | SKRTLAE010 Menu | -8.000 | -12.550 | 180° | F.Cu |
| TP1 | SPK_P | -38.875 | 7.100 | 0° | F.Cu |
| TP2 | SPK_N | -39.400 | -7.250 | 0° | F.Cu |
| TP3 | SWDIO | 23.000 | 10.300 | 0° | B.Cu |
| TP4 | SWDCLK | 25.540 | 10.300 | 0° | B.Cu |
| TP5 | nRESET | 28.080 | 10.300 | 0° | B.Cu |
| TP6 | +3V3 | 30.620 | 10.300 | 0° | B.Cu |
| TP7 | GND | 33.160 | 10.300 | 0° | B.Cu |
| U1 | MDBT50Q-1MV2 | 31.550 | 0.000 | 270° | F.Cu |
| U2 | TP4056 | -14.900 | -3.220 | 180° | F.Cu |
| U3 | MAX17048G+T10 | -4.100 | 11.800 | 90° | F.Cu |
| U4 | MAX98357AETE+T | -28.400 | -11.350 | 90° | F.Cu |
| U5 | AP2112K-3.3TRG1 | 2.600 | 11.880 | 0° | F.Cu |
| U6 | AP2112K-1.8TRG1 | -32.750 | -10.350 | 0° | F.Cu |
| U7 | SN74AXC2T245RSWR | -38.880 | -4.560 | 90° | F.Cu |
| U8 | SN74AXC2T245RSWR | -38.850 | 4.050 | 270° | F.Cu |
| Y1 | 32.768 kHz X1A0001410001 | 22.050 | -3.000 | 90° | F.Cu |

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

Routing uses F.Cu, In2.Cu and B.Cu for 1,029 segments and 148 plated vias (0.45 mm land, 0.20 mm drill). In1.Cu is reserved for the ground plane. The protected routes include the USB pair and both connector orientations, the direct F.Cu crystal branches, the display boost switching node and the microphone escapes beside the panel slot. Crystal branch trees are 4.92 and 4.75 mm on F.Cu. USB uses a coupled In2.Cu trunk with 0.30 mm centre spacing through the longest horizontal section. USB impedance, eye and enumeration are unverified on hardware.

KiCad 10.0.6 ERC reported zero errors and one warning for the grounded MAX98357A exposed pad. DRC reported zero violations, zero unconnected pads and zero schematic parity issues. The 67 CPL rows agree with KiCad's position export. [ERC](kicad/erc_report.txt) · [DRC](kicad/drc_report.txt)

## Licence

Copyright 2026 LordZNC. This source describes Open Hardware and is licensed under the [CERN-OHL-S v2](LICENSE).

You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-S v2 (<https://ohwr.org/cern_ohl_s_v2.txt>). This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions.

Source location: <https://github.com/Lord-ZuzurNC/Air-mes-Remote-Agent>
