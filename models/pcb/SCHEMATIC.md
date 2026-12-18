# ARA schematic rev 2.1

Open [ara.kicad_pro](kicad/ara.kicad_pro) with its local symbol and footprint tables. [Placement and case datums](README.md) · [Assembly and procurement](BOM_to_buy.md). Rev 1 used ESP32-S3 and is available at Git revision `c674632`.

## MCU, clock and SWD

U1 is the Raytac MDBT50Q-1MV2 with an integrated chip antenna, 32 MHz crystal and REG1 DC/DC inductor. VDD and VDDH are tied to the switched 3.3 V rail, within the 1.7–3.6 V normal-voltage range. This bypasses REG0, keeps GPIO at the switched logic level and leaves the existing hardware power latch in control. DCCH is open. C14 and C15 provide 10 µF and 100 nF near the module supply pads. Firmware can enable REG1 DC/DC. [Raytac vK, §§2.5, 3 and 8.3](https://cdn.sparkfun.com/assets/4/7/4/3/8/_nRF52840__MDBT50Q-1MV2___MDBT50Q-P1MV2_Ver.K_spec.pdf) · [Nordic power supply](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/power.html)

Y1 is the external 32.768 kHz Epson FC-135R X1A0001410001 (7 pF CL, 50 kΩ maximum ESR). Nordic specifies 4 pF per input, up to 100 kΩ crystal ESR and 0.5 µW maximum crystal drive. Assuming 0.9 pF per terminal for the module and board together gives `Cext = 2 × 7 − 4 − 0.9 = 9.1 pF` for equal C16/C17. Use the external LFXO in firmware and measure the fitted oscillator's frequency and start-up on a prototype. [Epson crystal](https://datasheet.lcsc.com/lcsc/1810010112_Seiko-Epson-X1A000141000100_C94674.pdf) · [Nordic CLOCK](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/clock.html)

TP3–TP7 provide SWDIO, SWDCLK, nRESET, target 3.3 V sense and GND. With the target powered by its own latch, use 3.3 V as VTref. Enable pin reset on P0.18 by programming the two UICR PSELRESET fields during first flash. The probe pads are 1.5 mm square at 2.54 mm pitch. [Nordic pin assignments](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/pin.html)

## Pin assignment

| Net | nRF52840 signal | Raytac pad |
| --- | --- | ---: |
| `+3V3` | VDD | 28 |
| `+3V3` | VDDH | 30 |
| `VBUS` | VBUS | 32 |
| `XTAL_32K_P` | XL1 | 17 |
| `XTAL_32K_N` | XL2 | 18 |
| `USB_D-` | D- | 34 |
| `USB_D+` | D+ | 35 |
| `nRESET` | P0.18/nRESET | 40 |
| `SWDIO` | SWDIO | 51 |
| `SWDCLK` | SWDCLK | 53 |
| `MIC_CLK` | P0.27 | 16 |
| `MIC_DATA` | P0.26 | 19 |
| `MIC_THSEL` | P0.04 | 20 |
| `MIC_WAKE` | P0.05 | 21 |
| `AMP_BCLK` | P0.06 | 22 |
| `AMP_LRCLK` | P0.07 | 23 |
| `AMP_DIN` | P0.08 | 24 |
| `AMP_EN` | P1.08 | 25 |
| `EPD_SCK` | P1.09 | 26 |
| `EPD_MOSI` | P0.11 | 27 |
| `EPD_CS` | P0.12 | 29 |
| `EPD_DC` | P0.14 | 36 |
| `EPD_RST` | P0.13 | 37 |
| `EPD_BUSY` | P0.16 | 38 |
| `GAUGE_SCL` | P0.15 | 39 |
| `GAUGE_SDA` | P0.17 | 41 |
| `PWR_HOLD` | P0.19 | 42 |
| `PWR_BTN_SENSE` | P0.21 | 43 |
| `CHRG` | P0.20 | 44 |
| `STDBY` | P0.22 | 46 |
| `BTN_TALK` | P1.00 | 47 |
| `BTN_STOP` | P0.24 | 48 |
| `BTN_MENU` | P0.25 | 49 |
| `GAUGE_ALRT` | P1.02 | 50 |
| `GND` | GND | 1, 2, 15, 33, 55 |

The high-speed PDM, I²S, SPI and I²C signals use unrestricted GPIO. P1.02 handles the alert input at standard drive and under 10 kHz. Leave the NFC defaults on P0.09 and P0.10 intact. Those pads and other unused lands are open. [Raytac vK, §§2.5–2.6](https://cdn.sparkfun.com/assets/4/7/4/3/8/_nRF52840__MDBT50Q-1MV2___MDBT50Q-P1MV2_Ver.K_spec.pdf) · [Nordic pin assignments](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/pin.html)

## USB and charging

J1 is the Shou Han TYPE-C 16PIN 2MD(073). A6/B6 join as D+ and A7/B7 as D−. Each feeds U1 through a 27 Ω series resistor (R16/R17) near the module. R4/R5 are individual 5.1 kΩ CC terminations. Shield and ground contacts go to GND. VBUS feeds the charger and Raytac pin 32 for native USB cable detection. C13 provides local 100 nF bypass. The module handles its DECUSB net internally. Main power must be on for USB data. SBU contacts are open. [Shou Han drawing](https://www.hestore.eu/en/prod_getfile.php?id=17786#page=7) · [Raytac vK, §8.3](https://cdn.sparkfun.com/assets/4/7/4/3/8/_nRF52840__MDBT50Q-1MV2___MDBT50Q-P1MV2_Ver.K_spec.pdf) · [Nordic power supply](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/power.html)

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
The active-low ALRT output uses P1.02’s internal pull-up while on.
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

MK1 is the TDK T5838 on the nRF52840 hardware PDM peripheral. Its VDD range is 1.62–1.98 V. U6 (AP2112K-1.8TRG1) supplies 1.8 V from switched 3.3 V. U7 translates CLK down and DATA up. U8 translates THSEL down and WAKE up for acoustic activity detection. Both translators use A at 3.3 V and B at 1.8 V, DIR1 high, DIR2 low and OE low. R14 and R15 hold the CLK and THSEL inputs low during reset. SELECT is tied to 1.8 V for the left PDM slot. C23 is the local mic bypass and C28–C31 bypass the translator supplies. AAD firmware sends the TDK one-wire command on THSEL with PDM CLK running above 50 kHz and uses the active-high WAKE signal as an interrupt. AAD can wake the powered MCU from sleep. The hardware latch removes microphone power when the pendant is fully off. [TDK DS-000383 v1.2](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-01/DS-000383-T5838-Datasheet-v1.2.pdf) · [TI SN74AXC2T245](https://www.ti.com/lit/ds/symlink/sn74axc2t245.pdf)

U4 (MAX98357AETE+T) uses the nRF52840 I²S peripheral in master transmit mode (SCK, LRCK and SDOUT) and VBAT. C24/C25 are 10 µF and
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
and the panel manufacturer's reference circuit. Firmware drives SCK and MOSI from the nRF52840 SPIM peripheral and uses discrete GPIO for CS, DC, RST and BUSY.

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

## KiCad ERC

Use the regeneration commands in the [PCB README](README.md). U4.17 is the library symbol’s unspecified exposed pad. It is joined to GND as required by the amplifier datasheet, which causes the single ERC warning when connected to U4.3.
