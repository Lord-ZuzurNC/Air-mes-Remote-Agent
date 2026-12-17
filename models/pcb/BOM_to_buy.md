# ARA — shopping list for one prototype unit

The phone app handles computation. The pendant streams voice audio over BLE, drives the e-paper display and runs the local menu and pet. Quantities are for one pendant or one shared bench setup. The electronics use the rev 1 schematic as their baseline. The Raytac module is the next MCU and the board redesign is pending.

PCB references and quantities follow [ara.kicad_sch](kicad/ara.kicad_sch) and [SCHEMATIC.md](SCHEMATIC.md). Distributor minimums can exceed the unit quantities. Use the specified manufacturer with each catalog code.

## A. PCB electronics

| Part | Manufacturer part number / specification | Qty | Distributor / code |
| --- | --- | ---: | --- |
| Target nRF52840 BLE module, chip antenna, about 10 × 15.5 × 2.2 mm (replaces U1) | Raytac `MDBT50Q-1MV2` | 1 | TME `MDBT50Q-1MV2` or SparkFun `WRL-21605` |
| Li-ion charger, ESOP-8 (U2) | TPOWER `TP4056` | 1 | LCSC `C382139` |
| Fuel gauge, TDFN-8 (U3) | Analog Devices / Maxim `MAX17048G+T10` | 1 | LCSC `C2682616` |
| I²S speaker amplifier, TQFN-16 (U4) | Analog Devices / Maxim `MAX98357AETE+T` | 1 | LCSC `C910544` |
| 3.3 V LDO, SOT-25 (U5) | Diodes Inc. `AP2112K-3.3TRG1` | 1 | LCSC `C51118` |
| 1.8 V microphone LDO, SOT-25 (U6) | Diodes Inc. `AP2112K-1.8TRG1` | 1 | LCSC `C176944` |
| Dual PDM level translator, UQFN-10 (U7) | TI `SN74AXC2T245RSWR` | 1 | LCSC `C1882550` |
| USB-C 16-pin top-mount receptacle (J1) | SHOU HAN `TYPE-C 16PIN 2MD(073)` | 1 | LCSC `C2765186` |
| JST-PH 2.0 mm side-entry battery header (J2) | JST `S2B-PH-SM4-TB(LF)(SN)` | 1 | LCSC `C295747` |
| 24-pin 0.5 mm top-contact display FPC receptacle (J3) | Hirose `FH12A-24S-0.5SH(55)` | 1 | LCSC `C506794` |
| Side-push SMT switches (SW1–SW4) | Alps Alpine `SKRTLAE010` | 4 | LCSC `C110293` |
| 47 µH boost inductor, 4030 (L1) | CENKER `CKCS4030-47uH/M` | 1 | LCSC `C354593` |
| N-channel MOSFETs, SC-70-3 (Q1–Q2) | Vishay `SI1308EDL-T1-GE3` | 2 | LCSC `C469327` |
| 30 V / 0.5 A Schottky diodes, SOD-123 (D1–D5) | onsemi `MBR0530T1G` | 5 | LCSC `C82046` |
| Bottom-port PDM MEMS microphone, LGA-7 (MK1) | TDK InvenSense `MMICT5838-00-012` | 1 | Mouser `410-MMICT5838-00-012` |
| 32.768 kHz crystal, 3215, 7 pF CL (Y1) | Epson FC-135R `X1A0001410001` | 1 | LCSC `C94674` |
| 10 pF C0G crystal load capacitors, 0402 (C16/C17) | FH `0402CG100J500NT` | 2 | LCSC `C1545` |
| 1 MΩ 1% boost gate pull-down, 0402 (R1) | Vishay `CRCW04021M00FKED` | 1 | LCSC `C482082` |
| 2.2 Ω 1% boost sense resistor, 0402 (R2) | Yageo `RC0402FR-072R2L` | 1 | LCSC `C327251` |
| 5.1 kΩ 1% USB-C CC resistors, 0402 (R4/R5) | UNI-ROYAL `0402WGF5101TCE` | 2 | LCSC `C25905` |
| 6.8 kΩ 1% charger PROG resistor, 0402 (R6) | UNI-ROYAL `0402WGF6801TCE` | 1 | LCSC `C25917` |
| 4.7 kΩ 1% I²C pull-ups, 0402 (R7/R8) | UNI-ROYAL `0402WGF4701TCE` | 2 | LCSC `C25900` |
| 100 kΩ 1% pull-downs, 0402 (R9–R11, R13/R14) | UNI-ROYAL `0402WGF1003TCE` | 5 | LCSC `C25741` |
| 634 kΩ 1% amplifier mode resistor, 0402 (R12) | Yageo `AC0402FR-07634KL` | 1 | DigiKey `13-AC0402FR-07634KLCT-ND` |
| 4.7 µF / 25 V X5R display capacitors, 0603 (C3/C4) | Samsung `CL10A475KA8NQNC` | 2 | LCSC `C69335` |
| 1 µF / 25 V X5R display capacitors, 0603 (C2, C5–C7, C9–C12) | Samsung `CL10A105KA8NNNC` | 8 | LCSC `C5673` |
| 10 µF / 10 V X5R rail capacitors, 0603 (C14, C18/C19, C24) | Samsung `CL10A106KP8NNNC` | 4 | LCSC `C19702` |
| 100 nF X7R bypass capacitors, 0402 (C15, C20, C23, C25, C28/C29) | Samsung `CL05B104KO5NNNC` | 6 | LCSC `C1525` |
| 1 µF / 25 V X5R LDO capacitors, 0402 (C21/C22, C26/C27) | Samsung `CL05A105KA5NQNC` | 4 | LCSC `C52923` |

**Raytac sourcing, 2026-12-17.** TME and SparkFun list stock, with SparkFun at $8.95. The project sourcing snapshot lists LCSC `C5118826` at zero stock ($17.83) and Mouser out of stock with a February 2027 restock estimate. LCSC `C5119772` is the Raytac `MDBT50Q-P1MV2` PCB-antenna variant, also zero stock ($7.52 in the snapshot). The supplier for the selected chip-antenna module is open. [TME](https://www.tme.eu/en/details/mdbt50q-1mv2/iot-wifi-bluetooth-modules/raytac/) · [SparkFun](https://www.sparkfun.com/nordic-nrf52840-ble-module-mdbt50q-1mv2.html) · [LCSC Raytac listings](https://www.lcsc.com/brand/560-12577.html)

The redesign must confirm the low-frequency clock source and load capacitors, MCU rail decoupling (C14/C15), USB wiring and SWD pad layout. R12 remains a required 0402 part. DigiKey lists an in-stock cut-tape source for the Yageo part. [DigiKey R12](https://www.digikey.com/en/products/detail/yageo/AC0402FR-07634KL/5895462)

### ESP32-only, drop when the schematic is redone for the nRF52840

The following rows document the existing rev 1 circuit.

| Part | Manufacturer part number / specification | Qty | Distributor / code |
| --- | --- | ---: | --- |
| Legacy MCU module (U1, obsolete for the nRF52840 build) | Espressif `ESP32-S3-WROOM-1-N16R8` | 1 on rev 1 / 0 on nRF52840 | Mouser `356-ESP32S3WRM1N16R8` |
| 10 kΩ 1% EN pull-up, 0402 (R3) | UNI-ROYAL `0402WGF1002TCE` | 1 on rev 1 / 0 on nRF52840 | LCSC `C25744` |
| 1 µF / 25 V X5R EN delay capacitor, 0402 (C13) | Samsung `CL05A105KA5NQNC` | 1 on rev 1 / 0 on nRF52840 | LCSC `C52923` |

TP3–TP7 are bare EN, BOOT, UART TX, UART RX and ground programming pads on rev 1. Replace the interface with the nRF52840 SWD connection. Rev 1 uses the internal GPIO0 strapping pull-up and has no separate strapping resistor to buy.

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
| Four-layer bare PCB | ARA nRF52840 fabrication files pending | 1 | Prototype PCB fab, job code not checked |
| SMT paste stencil | ARA nRF52840 paste layers pending | 1 | PCB fab or stencil service, job code not checked |

Release the PCB and stencil together after the nRF52840 schematic and layout are complete. The case bosses still have a Ø1.7 mm tapping pilot and must be resized for the selected heat-set inserts. The boss resize is pending. Check battery plug fit and polarity against J2 (pad 1 positive, pad 2 ground), and verify the panel's controller, FPC contact side and folded pin order before assembly.

Print the bottom shell and bezel from [models/case](../case/README.md). The repository also provides a button-cap STL for four separate caps if using that case detail. See the [case design in DESIGN.md](../../docs/DESIGN.md) for the M2 screw specification.

## Tools & consumables

The listed models are examples. Match the SWD cable or pogo adapter to the pad layout in the new board.

| Category | Tool / consumable | Reference | Qty | Distributor / code |
| --- | --- | --- | ---: | --- |
| Soldering | Temperature-controlled soldering iron | Bakon `BK605D` | 1 | LCSC `C48951506` |
| Soldering | Hot-air rework station | Bakon `BK858S` | 1 | LCSC `C42433896` |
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

## Codes not to order

| Part | Avoid | Use for this build | Reason |
| --- | --- | --- | --- |
| 3.3 V LDO | LCSC `C23380830` | LCSC `C51118` | TECH PUBLIC uses the same MPN as the specified Diodes Inc. part. |
| Si1308EDL | LCSC `C7603347` | LCSC `C469327` | TECH PUBLIC uses the same MPN as the specified Vishay part. |
| USB-C receptacle | LCSC `C668623`, `C2858274` | LCSC `C2765186` | Both older codes have six pins. The rev 1 board uses the 16-pin top-mount footprint. |
| J3 display FPC | LCSC `C202112` | LCSC `C506794` | The old option has bottom contacts. Rev 1 uses top contacts. |
| Raytac module | LCSC `C5119772` | Raytac `MDBT50Q-1MV2` | The `P1MV2` suffix identifies the PCB-antenna variant. |
| R12, 634 kΩ 0402 | LCSC `C227175` while unavailable | DigiKey `13-AC0402FR-07634KLCT-ND` | Same Yageo MPN. The LCSC code was out of stock at the rev 1 check. |

## How the codes were checked

- The retained LCSC board codes come from the distributor product-detail checks recorded on 2026-11-21 and the manufacturer, package and part-number checks in the [rev 1 BOM delta](SCHEMATIC.md#bom-delta) dated 2026-12-11.
- The LCSC check requests `curl -s -A "Mozilla/5.0" "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=CXXXX"`. Compare `brandNameEn`, the MPN and package against the specified part. The endpoint failed DNS resolution in this session. The Raytac codes and Bakon tools could be cross-checked against the distributor's public listings. The TOPLIA catalog codes could not be verified. [LCSC Raytac listings](https://www.lcsc.com/brand/560-12577.html) · [BK605D](https://www.lcsc.com/product-detail/C48951506.html) · [BK858S](https://www.lcsc.com/product-detail/C42433896.html)
- DigiKey's product page confirms the R12 cut-tape code and specifications. The B&F screw code is carried over from [DESIGN.md](../../docs/DESIGN.md). The Farnell speaker code matches its `CDS-20144-L100` product listing and the manufacturer's data sheet specifies 30 AWG wire. [DigiKey R12](https://www.digikey.com/en/products/detail/yageo/AC0402FR-07634KL/5895462) · [Farnell speaker](https://de.farnell.com/same-sky/cds-20144-l100/lautsprecher-4ohm-92db-1w-480hz/dp/4814237) · [Same Sky data sheet](https://www.sameskydevices.com/product/resource/cds-20144-l100.pdf#page=2)
