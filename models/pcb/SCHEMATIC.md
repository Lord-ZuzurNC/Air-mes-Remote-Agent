# ARA — schematic rev 1

**2026-12-17:** This is the ESP32-S3 rev 1 schematic record. The
[nRF52840 decision](../../docs/DESIGN.md#mcu--nrf52840-decided-2026-12-17)
supersedes rev 1, and the schematic and PCB redraw is pending. The new
board needs SWD access for the first flash. See the [parts and tools reference](BOM_to_buy.md).

Single sheet in `kicad/ara.kicad_sch`. Open `kicad/ara.kicad_pro` to
load the project symbol and footprint tables. The `ara.net` export
drives the rev 1 placement in `kicad/ara.kicad_pcb`. See the
[PCB README](README.md) for coordinates, case fit and parity results.

## MCU and programming

U1 is the ESP32-S3-WROOM-1-N16R8. C14 and C15 are 10 µF and 100 nF on
3.3 V at the module. R3 (10 kΩ) and C13 (1 µF) delay EN by an RC time
constant of 10 ms. TP3 is EN, TP4 is BOOT, TP5 is UART0 TX, TP6 is UART0
RX and TP7 is ground. GPIO0 uses its internal strapping pull-up. The
module pin names and exclusions come from Espressif's WROOM-1/WROOM-1U
datasheet, *Pin Definitions* and *Strapping Pins*. Component values come
from the module *Peripheral Schematics* and Espressif's ESP32-S3 hardware
design guidelines, *Power Supply* and *Chip Power-up and Reset Timing*.
The PCB pads are 1.5 mm square. [Module datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [Hardware design guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)

Y1 is the Epson FC-135R X1A0001410001, 32.768 kHz, 3215, 7 pF load and
50 kΩ maximum ESR. C16 and C17 are equal 10 pF C0G. Using
`CL = C16 × C17 / (C16 + C17) + Cstray` and an assumed 2 pF of combined
pin and board stray capacitance gives 7 pF. The Espressif *RTC Clock*
section allows up to 70 kΩ ESR and says the parallel bias resistor
generally need not be populated. [Epson characteristics table](https://datasheet.lcsc.com/lcsc/1810010112_Seiko-Epson-X1A000141000100_C94674.pdf) · [Espressif RTC clock](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#rtc-clock-optional)

## USB and charging

J1 is the Shou Han TYPE-C 16PIN 2MD(073), on the KiCad GCT USB4105
16-position top-mount land pattern. A6/B6 join at D+ and A7/B7 at D−.
The contacts feed U1's native USB Serial/JTAG. R4/R5 are individual
5.1 kΩ 1% CC terminations from the USB Type-C cable and connector
specification, *CC Terminations / Rd*. Shield and all ground contacts
go to GND. All VBUS contacts go to the charger input. SBU contacts
are open. The ESD array is deliberately omitted. The land pattern uses
the Shou Han drawing's pad pitch, tab slots and locating holes. [Shou Han drawing, rev A](https://www.hestore.eu/en/prod_getfile.php?id=17786#page=7) · [USB Type-C specification](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-24)

U2 is the TPOWER TP4056. CE follows VBUS, TEMP is grounded to disable
temperature sensing, and C18/C19 are 10 µF at VCC and BAT. R6 is 6.8 kΩ
1% per the board decision. The TPOWER programming multiplier of 1100
gives about 162 mA nominal, or 0.46C for a 350 mAh cell. The earlier
~180 mA estimate used a multiplier of 1200. CHRG and STDBY are
active-low open-drain and use firmware-enabled GPIO pull-ups. J2 pad 1
is VBAT and pad 2 is GND. The battery cable polarity is unverified.
The load and battery share BAT, so the load counts toward the charger's
termination current. [TPOWER C382139 datasheet, typical application, pin functions and charge-current programming](https://atta.szlcsc.com/upload/public/pdf/source/20190327/C382139_EC85960E6FE3E26856C240C81751A184.pdf)

## Fuel gauge

U3 is the MAX17048G+T10. CELL and VDD go to VBAT, with C20 (100 nF) at
VDD. CTG, QSTRT, GND and the exposed pad go to GND. R7/R8 are 4.7 kΩ
pull-ups to switched 3.3 V, a design value for the short I²C bus.
The active-low ALRT output uses GPIO40's internal pull-up while on.
The gauge remains on VBAT when the 3.3 V rail turns off. [MAX17048 rev. 7, Pin/Bump Descriptions, Figure 14 and Table 3](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf)

## Power and buttons

U5 is the AP2112K-3.3TRG1, fed by VBAT. C21/C22 are 1 µF X5R at
input and output, per AP2112 *Typical Application Circuit*, note 4.
R9 (100 kΩ) pulls EN low. SW1 applies VBAT through D4. Once firmware
asserts PWR_HOLD, D5 keeps EN high. The AP2112-3.3 *Electrical
Characteristics* specifies 1.5 V minimum for a high input and 0.4 V
maximum for low. The MBR0530T1G electrical table gives a forward drop
of at most 0.375 V at 100 mA and 25 °C, well above the latch current
of tens of µA. R11 (100 kΩ) defines HOLD low during reset. Firmware
drives HOLD low to turn off after SW1 is released. U5 switches off the
3.3 V rail and the downstream 1.8 V rail. The charger, gauge and
shutdown amplifier stay on the cell. [AP2112 datasheet](https://www.diodes.com/datasheet/download/AP2112.pdf) · [MBR0530T1G characteristics](https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf)

SW1's switched battery node drives only Q2's gate and D4, with R10
(100 kΩ) returning the gate to ground. Q2 is another Si1308EDL. Its
open drain pulls PWR_BTN_SENSE low when pressed, with the MCU's internal
pull-up setting the released level. This keeps 4.2 V at the gate and
off the MCU input. The MOSFET is specified down to 1.8 V gate drive.
The three latch pull-down values are design choices for defined reset
states at tens of µA. SW2/SW3/SW4 each short their own GPIO to ground
and use internal pull-ups. The 100 kΩ HOLD pull-down and the EN branch
draw roughly 60 µA combined while latched at 3.3 V. [Vishay Si1308EDL datasheet, absolute maximum ratings and static characteristics](https://www.vishay.com/en/product/63399/)

## Audio

MK1 is the TDK T5838 on I2S0 PDM RX. DS-000383 v1.1 Tables 1, 6 and
8 specify 1.62–1.98 V supply, 1.8 V nominal, and logic thresholds for
that supply. U6 (AP2112K-1.8TRG1) generates 1.8 V from switched 3.3 V.
C26/C27 are 1 µF X5R, from the AP2112 typical circuit. U7
(SN74AXC2T245RSWR) translates the clock down and the data up. Table
4-1 and §7.4 define DIR1 = VCCA (A1 to B1), DIR2 = GND (B2 to A2) and
OE = GND (enabled). C28/C29 are 100 nF X7R, one per rail per TI Figure
8-1 and §8.3. R14 (100 kΩ) holds the MCU-side clock low during reset.
C23 is the microphone's local 100 nF X7R. SELECT goes to 1.8 V for the
left slot. THSEL is grounded and WAKE is open, as allowed by TDK §3.1
for plain PDM. There is no AAD firmware function to consume WAKE.
The data line has no pull resistor per TDK §7.3. The footprint uses
the land and stencil drawings in §9 and the package outline in §11,
with a Ø0.5 mm NPTH at the acoustic port. U6 adds about 55 µA typical
while the main rail is on. [TDK DS-000383 v1.1](https://www.mouser.lt/datasheet/2/400/DS_000383_T5838_Datasheet_v1_1-3217881.pdf) · [TI SCES879A](https://www.ti.com/lit/ds/symlink/sn74axc2t245.pdf) · [AP2112 datasheet](https://www.diodes.com/datasheet/download/AP2112.pdf)

U4 (MAX98357AETE+T) uses I2S1 PCM and VBAT. C24/C25 are 10 µF and
100 nF. GAIN_SLOT to VBAT selects 6 dB, a modest gain for speech with
digital volume control and the 4 Ω speaker. R12 (634 kΩ, 1%) is the
Table 6 RLARGE value for 3.3 V logic. High on AMP_EN selects the
mono mix (left + right)/2. Low shuts the amplifier down. R13
(100 kΩ) holds the controlling GPIO low during reset, upstream of
R12. TP1 and TP2 carry OUTP and OUTN directly to the speaker.
[Analog Devices datasheet, Electrical Characteristics, Tables 5/6 and Figures 5/19](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf)

## Display

J3 is the top-contact Hirose FH12A-24S-0.5SH(55) on the shared FH12
land pattern. The fold and orientation in the floorplan give J3 pad
`25 − FPC pin`. Panel pins 1, 4, 6, 7 and 19 are open. BS is grounded
for 4-wire SPI. VDDIO and VCI are on 3.3 V. The display has no load
switch. Firmware uses SSD1680 deep sleep.

The boost values come from the [GDEY0213B74 spec, §5 and §12](https://files.seeedstudio.com/wiki/Other_Display/213-epaper/GDEY0213B74.pdf)
and the [PCB README, Display boost circuit](README.md#display-boost-circuit).

| Ref | Value | Connection |
| --- | --- | --- |
| L1 | 47 µH, 500 mA reference minimum | 3.3 V to EPD_SW |
| Q1 | Si1308EDL | Gate GDR, drain EPD_SW, source RESE |
| R1 | 1 MΩ | GDR to ground |
| R2 | 2.2 Ω | RESE to ground |
| D1 | MBR0530T1G | Anode PREVGL, cathode CP |
| D2 | MBR0530T1G | Anode CP, cathode ground |
| D3 | MBR0530T1G | Anode EPD_SW, cathode PREVGH |
| C3 | 4.7 µF / 25 V | EPD_SW to CP |
| C4 | 4.7 µF / 25 V | 3.3 V to ground |
| C2/C5/C6/C7 | 1 µF / 25 V each | VSH2/PREVGH/VCI/VDD respectively to ground |
| C9/C10/C11/C12 | 1 µF / 25 V each | VSH1/VSL/PREVGL/VCOM respectively to ground |

All resistors and small support capacitors use 0402. The ten display
capacitors retain the 0603 sizes from the floorplan and BOM for their
25 V rating and effective capacitance under boost bias. C14, C18,
C19 and C24 use 0603 for 10 µF at 10 V with better bias margin.
The 1 µF support parts use 0402 X5R. The 100 nF parts use 0402 X7R.

## GPIO assignment

The display occupies the module's adjacent IO9–IO14 bank. Audio and
USB use grouped pins. The remaining management and button nets use the
available pads on both sides. Mapping uses the KiCad module symbol
and the Espressif pin definition table.

| GPIO | Module pad | Net |
| --- | --- | --- |
| 0 | 27 | `BOOT` (test pad only) |
| 1 | 39 | `CHRG` |
| 2 | 38 | `STDBY` |
| 4 | 4 | `MIC_CLK` |
| 5 | 5 | `MIC_DATA` |
| 6 | 6 | `AMP_BCLK` |
| 7 | 7 | `AMP_LRCLK` |
| 8 | 12 | `AMP_DIN` |
| 9 | 17 | `EPD_BUSY` |
| 10 | 18 | `EPD_CS` |
| 11 | 19 | `EPD_MOSI` |
| 12 | 20 | `EPD_SCK` |
| 13 | 21 | `EPD_DC` |
| 14 | 22 | `EPD_RST` |
| 15 | 8 | `XTAL_32K_P` |
| 16 | 9 | `XTAL_32K_N` |
| 17 | 10 | `AMP_EN` |
| 18 | 11 | `PWR_HOLD` |
| 19 | 13 | `USB_D-` |
| 20 | 14 | `USB_D+` |
| 21 | 23 | `PWR_BTN_SENSE` |
| 38 | 31 | `GAUGE_SDA` |
| 39 | 32 | `GAUGE_SCL` |
| 40 | 33 | `GAUGE_ALRT` |
| 41 | 34 | `BTN_TALK` |
| 42 | 35 | `BTN_STOP` |
| 43 | 37 | `UART0_TX` |
| 44 | 36 | `UART0_RX` |
| 47 | 24 | `BTN_MENU` |

GPIO3/45/46 are open for strapping. GPIO35/36/37 are reserved for
octal PSRAM. GPIO48 is open.

## BOM delta

Quantities are per board. Existing LCSC fields come from the verified
shopping list. New codes were read from LCSC's product-detail data on 2026-12-11
(model, brand, package, stock all match) except where a line says
otherwise; the schematic's LCSC fields for them are still blank.

| BOM line or refs | Change | LCSC |
| --- | --- | --- |
| A6 / J1 | Replace the 6-pin C668623 with Shou Han TYPE-C 16PIN 2MD(073) ×1 | C2765186 |
| A9 | Drop the bottom-contact option. Fit A8, Hirose FH12A-24S-0.5SH(55) ×1 | C506794 retained, C202112 removed |
| B1 / MK1 | Replace ICS-43434 with TDK InvenSense MMICT5838-00-012 ×1 | Not at LCSC; Mouser 410-MMICT5838-00-012 |
| A13 / D4–D5 | Add two onsemi MBR0530T1G to the original three | C82046 |
| A12 / Q2 | Add one Vishay Si1308EDL-T1-GE3 for Power sense | C469327 |
| A14 / R1 | Replace 0603 1 MΩ with 0402 Vishay CRCW04021M00FKED ×1 | C482082 |
| A15 / R2 | Replace 0603 2.2 Ω with 0402 Yageo RC0402FR-072R2L ×1 | C327251 |
| C1 / R4–R5 | 0402 UNI-ROYAL 0402WGF5101TCE ×2 replaces 0603 CC resistors | C25905 |
| C2 / R6 | 0402 UNI-ROYAL 0402WGF6801TCE ×1 replaces 0603 PROG resistor | C25917 |
| C3 / R3 | 0402 UNI-ROYAL 0402WGF1002TCE ×1 replaces 0603 EN pull-up | C25744 |
| C4 / R7–R8 | 0402 UNI-ROYAL 0402WGF4701TCE ×2 replaces 0603 I²C pull-ups | C25900 |
| C5 / R12 | Replace 0603 100 kΩ amp pull-up with 0402 Yageo AC0402FR-07634KL ×1 | C227175 matches but **0 in stock**: pick another 0402 634 kΩ 1 % |
| R9–R11, R13–R14 | Add 0402 100 kΩ UNI-ROYAL 0402WGF1003TCE ×5 | C25741 |
| C7 / C15, C20, C23, C25, C28–C29 | Replace 0603 100 nF with 0402 Samsung CL05B104KO5NNNC ×6, including two new translator bypasses | C1525 |
| C8 / C13, C21–C22, C26–C27 | Replace 0603 1 µF support parts with 0402 Samsung CL05A105KA5NQNC ×5, including U6 input/output | C52923 |
| Y1, C16–C17 | Add Epson X1A0001410001 ×1 and FH 0402CG100J500NT 10 pF C0G ×2 | C94674, C1545 |
| U6, U7 | Add Diodes Inc. AP2112K-1.8TRG1 ×1 and TI SN74AXC2T245RSWR ×1 | C176944, C1882550 |
| TP3–TP7 | Add five bare programming pads | PCB features |

## Checks

Run from `kicad/`.

```sh
python3 gen_schematic.py
kicad-cli sch erc --severity-all --output erc_report.txt ara.kicad_sch
kicad-cli sch export netlist --output ara.net ara.kicad_sch
```

The generator checks symbol pins against numbered footprint pads,
unique GPIO use, exclusions for PSRAM and strapping, and at least two
physical pins per named net. All 246 connected physical pins on 56 nets
in the KiCad export were checked against the generator. The power
flags identify the external GND and VBUS sources for ERC.

ERC has one warning. KiCad types the MAX98357A exposed pad U4.17 as
`unspecified`, which warns when connected to U4.3 (`power_in`) on
GND. Analog Devices' pin description explicitly calls for grounding
the exposed pad for heat dissipation.

## Rev 1 bench checks

- R12 (634 kΩ 0402) has no in-stock LCSC code yet.
- J2 cable fit and battery polarity. The board assignment is pin 1
  positive and pin 2 ground.
- The [2026-12-16 case measurements](../case/README.md#rev-1-board-update)
  identify the panel as GDEY0213B74 and confirm the front-face FPC contacts.
  Verify the folded pin order and display operation at assembly.
- J1 fit on the eventual PCB and in the enclosure, including shell
  stake reach. USB signal integrity and inrush are unmeasured.
- Microphone footprint fit and acoustic seal. Check pin-1 orientation,
  stencil and port registration against a physical part. Check PDM
  timing and the translator's input during the microphone's high-Z
  interval and sleep.
- Crystal startup and actual load capacitance, low-battery LDO
  dropout, latch handoff and release over voltage and temperature,
  including hot reverse leakage through D4/D5.
- Charger current, thermal behavior, cell charge-rate limit, and
  termination under load. Boost capacitor DC-bias margin, R2 pulse
  dissipation, display rail voltages and speaker power are unmeasured.
- Rev 1 battery life was unmeasured. Its extra 1.8 V rail and enabled
  latch add current to the historical ESP32-S3 power estimate.
