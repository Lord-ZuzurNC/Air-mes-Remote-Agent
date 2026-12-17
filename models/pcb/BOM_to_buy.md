# ARA rev 2 purchasing reference

One pendant uses **70 fitted components**. The JLCPCB top-side assembly files request 67. Buy and hot-air fit U1 and MK1 after PCBA, and hand-solder J2. TP1–TP7 are bare copper pads. [Assembly package](jlcpcb/README.md) · [Schematic](SCHEMATIC.md)

## A. JLCPCB assembly

**Checked 2026-12-18** against JLCPCB's own parts search (code, maker, stock, Basic/Extended) and LCSC's product data (maker, stock). Every code below matched its maker and was in stock at JLCPCB that day; C1525, C19702, C52923, C26083, C25905, C25900 and C25741 are Basic, the rest Extended. Stock moves: re-check in the JLCPCB order preview.

| References | Qty | Manufacturer and part | Identity | JLCPCB classification |
| --- | ---: | --- | --- | --- |
| U2 | 1 | TPOWER TP4056 | [C382139](https://www.lcsc.com/product-detail/C382139.html) | [Extended](https://jlcpcb.com/partdetail/TPOWER-TP4056/C382139) |
| U3 | 1 | Maxim MAX17048G+T10 | [C2682616](https://www.lcsc.com/product-detail/C2682616.html) | [Extended](https://jlcpcb.com/partdetail/C2682616) |
| U4 | 1 | Maxim MAX98357AETE+T | [C910544](https://www.lcsc.com/product-detail/C910544.html) | [Extended](https://jlcpcb.com/partdetail/MaximIntegrated-MAX98357AETET/C910544) |
| U5 | 1 | Diodes Inc. AP2112K-3.3TRG1 | [C51118](https://www.lcsc.com/product-detail/C51118.html) | [Extended](https://jlcpcb.com/partdetail/C51118) |
| U6 | 1 | Diodes Inc. AP2112K-1.8TRG1 | [C176944](https://www.lcsc.com/product-detail/C176944.html) | [Extended](https://jlcpcb.com/partdetail/AP2112K-1.8TRG1/C176944) |
| U7, U8 | 2 | TI SN74AXC2T245RSWR | [C1882550](https://www.lcsc.com/product-detail/C1882550.html) | basic/extended not checked |
| J1 | 1 | SHOU HAN TYPE-C 16PIN 2MD(073) | [C2765186](https://www.lcsc.com/product-detail/C2765186.html) | [Extended](https://jlcpcb.com/partdetail/C2765186) |
| J3 | 1 | Hirose FH12A-24S-0.5SH(55) | [C506794](https://www.lcsc.com/product-detail/C506794.html) | basic/extended not checked |
| SW1–SW4 | 4 | Alps Alpine SKRTLAE010 | [C110293](https://www.lcsc.com/product-detail/C110293.html) | [Extended](https://jlcpcb.com/partdetail/ALPSALPINE-SKRTLAE010/C110293) |
| L1 | 1 | CENKER CKCS4030-47uH/M | [C354593](https://www.lcsc.com/product-detail/C354593.html) | [Extended](https://jlcpcb.com/partdetail/CENKER-CKCS4030_47uHM/C354593) |
| Q1, Q2 | 2 | Vishay SI1308EDL-T1-GE3 | [C469327](https://www.lcsc.com/product-detail/C469327.html) | [Extended](https://jlcpcb.com/partdetail/VishayIntertech-SI1308EDL_T1GE3/C469327) |
| D1–D5 | 5 | onsemi MBR0530T1G | [C82046](https://www.lcsc.com/product-detail/C82046.html) | [Extended](https://jlcpcb.com/partdetail/onsemi-MBR0530T1G/C82046) |
| Y1 | 1 | Epson FC-135R X1A0001410001, 32.768 kHz | [C94674](https://www.lcsc.com/product-detail/C94674.html) | [Extended](https://jlcpcb.com/partdetail/SeikoEpson-X1A0001410001/C94674) |
| C16, C17 | 2 | FH 0402CG9R1C500NT, 9.1 pF C0G 50 V | [C64366](https://www.lcsc.com/product-detail/C64366.html) | [Extended](https://jlcpcb.com/partdetail/C64366) |
| R1 | 1 | UNI-ROYAL 0402WGF1004TCE, 1 MΩ | [C26083](https://www.lcsc.com/product-detail/C26083.html) | [Basic](https://jlcpcb.com/partdetail/C26083) |
| R2 | 1 | Yageo RC0402FR-072R2L, 2.2 Ω | [C327251](https://www.lcsc.com/product-detail/C327251.html) | basic/extended not checked |
| R4, R5 | 2 | UNI-ROYAL 0402WGF5101TCE, 5.1 kΩ | [C25905](https://www.lcsc.com/product-detail/C25905.html) | [Basic](https://jlcpcb.com/partdetail/C25905) |
| R6 | 1 | UNI-ROYAL 0402WGF6801TCE, 6.8 kΩ | [C25917](https://www.lcsc.com/product-detail/C25917.html) | [Extended](https://jlcpcb.com/partdetail/26660-0402WGF6801TCE/C25917) |
| R7, R8 | 2 | UNI-ROYAL 0402WGF4701TCE, 4.7 kΩ | [C25900](https://www.lcsc.com/product-detail/C25900.html) | [Basic](https://jlcpcb.com/partdetail/26643-0402WGF4701TCE/C25900) |
| R9–R11, R13–R15 | 6 | UNI-ROYAL 0402WGF1003TCE, 100 kΩ | [C25741](https://www.lcsc.com/product-detail/C25741.html) | [Basic](https://jlcpcb.com/partdetail/C25741) |
| R12 | 1 | UNI-ROYAL 0402WGF6343TCE, 634 kΩ 1 % | [C270588](https://www.lcsc.com/product-detail/C270588.html) | [Extended](https://jlcpcb.com/partdetail/C270588) |
| R16, R17 | 2 | UNI-ROYAL 0402WGF270JTCE, 27 Ω | [C25100](https://www.lcsc.com/product-detail/C25100.html) | [Extended](https://jlcpcb.com/partdetail/UNIROYAL-0402WGF270JTCE/C25100) |
| C3, C4 | 2 | Samsung CL10A475KA8NQNC, 4.7 µF 25 V | [C69335](https://www.lcsc.com/product-detail/C69335.html) | [Extended](https://jlcpcb.com/partdetail/70449-CL10A475KA8NQNC/C69335) |
| C2, C5–C7, C9–C12 | 8 | Samsung CL10A105KA8NNNC, 1 µF 25 V | [C5673](https://www.lcsc.com/product-detail/C5673.html) | [Extended](https://jlcpcb.com/partdetail/6132-CL10A105KA8NNNC/C5673) |
| C14, C18, C19, C24 | 4 | Samsung CL10A106KP8NNNC, 10 µF 10 V | [C19702](https://www.lcsc.com/product-detail/C19702.html) | [Basic](https://jlcpcb.com/partdetail/C19702) |
| C13, C15, C20, C23, C25, C28–C31 | 9 | Samsung CL05B104KO5NNNC, 100 nF X7R | [C1525](https://www.lcsc.com/product-detail/C1525.html) | [Basic](https://jlcpcb.com/partdetail/C1525) |
| C21, C22, C26, C27 | 4 | Samsung CL05A105KA5NQNC, 1 µF 25 V | [C52923](https://www.lcsc.com/product-detail/C52923.html) | [Basic](https://jlcpcb.com/partdetail/C52923) |

### Hand-fit after JLCPCB

| Ref | Qty | Part | Source |
| --- | ---: | --- | --- |
| U1 | 1 | Raytac MDBT50Q-1MV2 chip-antenna module | [TME](https://www.tme.eu/en/details/mdbt50q-1mv2/iot-wifi-bluetooth-modules/raytac/) or [SparkFun WRL-21605](https://www.sparkfun.com/nordic-nrf52840-ble-module-mdbt50q-1mv2.html). [LCSC C5118826](https://www.lcsc.com/product-detail/C5118826.html) was at zero stock in the project’s sourcing snapshot. |
| MK1 | 1 | TDK InvenSense MMICT5838-00-012 | [Mouser 410-MMICT5838-00-012](https://www.mouser.com/ProductDetail/TDK-InvenSense/MMICT5838-00-012) |
| J2 | 1 | JST S2B-PH-SM4-TB(LF)(SN), battery header | [LCSC C295747](https://www.lcsc.com/product-detail/C295747.html). Out of stock at JLCPCB on 2026-12-18; large pads, iron-solderable. |

## B. Fabrication and mechanical

| Part | Manufacturer part number / specification | Qty | Distributor / code |
| --- | --- | ---: | --- |
| Bare 2.13-inch 250 × 122 SSD1680 e-paper panel | Good Display `GDEY0213B74` | 1 | Good Display shop / AliExpress Good Display Official Store, code not checked |
| Protected 3.7 V 350 mAh Li-Po battery | EEMB `LP702030` | 1 | Amazon.fr `B095W1XHVY` |
| 20 × 14 mm, 4 Ω, 1 W speaker | Same Sky `CDS-20144` (solder pads) or `CDS-20144-L100` (wire leads) | 1 | DigiKey `102-3542-ND` (pad version) or Farnell `4814237` (wired version) |
| Speaker leads to TP1/TP2, 28–30 AWG, about 15 mm each after trimming | Generic hookup wire or factory leads on `CDS-20144-L100` | 2 | Electronics supplier, code not checked, or supplied with Farnell `4814237` |
| M2 × 0.4 × 8 mm machine screws, pan or cheese head Ø ≤ 3.9 mm, Phillips or Pozidriv | B&F `MPMS 002 0008 PH` or Multicomp Pro `MP007336` | 2 | DigiKey `H739-ND` or Farnell `3755262` |
| M2 × 0.4 brass heat-set threaded inserts for PETG | Insert model/outer dimensions to be selected | 2 | 3D-print hardware supplier, code not checked |
| Display backing foam pad, about 59 × 29 mm for a 0.32 mm compressed gap | Material and free thickness to be selected | 1 | Foam supplier, code not checked |
| Microphone acoustic gasket | Geometry and material to be selected | 1 | Gasket supplier or cut from sheet, code not checked |
| Speaker gasket | Geometry and material to be selected | 1 | Gasket supplier or cut from sheet, code not checked |
| PETG filament for bottom shell and bezel | Generic PETG, `ara_bottom_shell.stl` and `ara_bezel.stl` | 1 print set, about 17 g before waste | Filament supplier, code not checked |
| Four-layer 1.0 mm PCB with top-side PCBA | ARA rev 2 | 1 | [JLCPCB files](jlcpcb/README.md) |
| Optional hand-fit SMT stencil | ARA rev 2 F.Paste Gerber | 1 shared | PCB fab or stencil service |

The case bosses still have a Ø1.7 mm tapping pilot and must be resized for the selected heat-set inserts. The boss resize is pending. Check battery plug fit and polarity against J2 (pad 1 positive, pad 2 ground), and verify the panel's controller, FPC contact side and folded pin order before assembly.

Print the bottom shell and bezel from [models/case](../case/README.md). The repository also provides a button-cap STL for four separate caps if using that case detail. See the [case design in DESIGN.md](../../docs/DESIGN.md) for the M2 screw specification.

## Tools & consumables

The listed models are examples. Use five 2.54 mm-pitch pogo contacts for the board’s SWD row.

| Category | Tool / consumable | Reference | Qty | Distributor / code |
| --- | --- | --- | ---: | --- |
| Soldering | Temperature-controlled soldering iron | Bakon `BK605D` | 1 | Electronics supplier |
| Soldering | Hot-air rework station | Bakon `BK858S` | 1 | Electronics supplier |
| Soldering | No-clean liquid rosin flux | BEEYUIHF `#923`, 30 mL | 1 bottle | Amazon.fr, code not checked |
| Soldering | Lead-free solder paste, Sn42Bi58, 138 °C | BEEYUIHF, 20 g, MPN not shown | 1 container | Amazon.fr, code not checked |
| Soldering | Lead-free 0.6 mm flux-core solder wire | Sn99.3Cu0.7, MPN not shown | 1 spool | Amazon.fr, code not checked |
| Soldering | Desoldering braid | 1.0–3.5 mm widths, MPN not shown | 1 set | Amazon.fr, code not checked |
| Soldering | Tip-cleaning kit | Brass wool, holder and sponge, MPN not shown | 1 kit | Amazon.fr, code not checked |
| Soldering | SMD soldering practice board and components (optional) | Generic SMT/SMD practice kit | 1 kit | Electronics supplier or AliExpress, code not checked |
| Soldering | Solder-fume extractor | Model to be selected | 1 | Bench-tool supplier, code not checked |
| Measuring | Digital multimeter | ANENG `681` | 1 | Amazon.fr, code not checked |
| Measuring | 150 mm digital caliper | Kynup 150 mm, MPN not shown | 1 | Amazon.fr, code not checked |
| Ease of life | PCB holder | Goobay `51220` | 1 | Amazon.fr, code not checked |
| Ease of life | Benchtop 10× magnifier lamp on stand | ARTDOT 10×, MPN not shown | 1 | Amazon.fr, code not checked |
| Ease of life | Round-tip ESD tweezers | TOPLIA `PT04-008` | 1 | LCSC, code not checked |
| Ease of life | Straight ultra-fine ESD tweezers | TOPLIA `PT04-007` | 1 | LCSC, code not checked |
| Ease of life | 99.9% isopropyl alcohol | EQM `ECO-301` | 1 bottle | Amazon.fr, code not checked |
| Ease of life | High-temperature polyimide tape (Kapton-type) | Gebildet assorted widths, MPN not shown | 1 roll or set | Amazon.fr, code not checked |
| Ease of life | Cutting pliers | HOUSERAN 3-piece set, MPN not shown | 1 set | Amazon.fr, code not checked |
| Ease of life | ESD work mat and wrist strap | Groundable kit, model to be selected | 1 kit | Bench-tool supplier, code not checked |
| Ease of life | Heat-resistant silicone work mat | Model to be selected | 1 | Bench-tool supplier, code not checked |
| Programming | SWD debug probe and target leads for first flash of the blank module | Raspberry Pi Pico running debugprobe firmware or SEGGER J-Link EDU Mini | 1 setup | Raspberry Pi reseller or SEGGER distributor, code not checked |
| Programming | USB-C data cable for the pendant | USB-C data-capable cable, model to be selected | 1 | Cable supplier, code not checked |
| Printing/assembly | M2 heat-set insert tip for soldering iron | Model to match selected inserts and iron | 1 | 3D-print hardware supplier, code not checked |
| Printing/assembly | Screwdriver matching the screws | PH0 (Phillips) or PZ0 (Pozidriv), model to be selected | 1 | Hand-tool supplier, code not checked |
| Printing/assembly | PETG-capable 3D printer access | Printer or print service to be selected | 1 print job | Makerspace or print service, code not checked |
