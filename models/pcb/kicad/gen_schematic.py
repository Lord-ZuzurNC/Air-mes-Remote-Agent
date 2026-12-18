#!/usr/bin/env python3
"""Write the ARA schematic and local libraries as KiCad text. Run with Python 3."""
import json
import re
import uuid
from collections import Counter
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = Path("/usr/share/kicad")
GND, VBAT, VBUS, V33, V18 = "GND", "VBAT", "VBUS", "+3V3", "+1V8"
PIN = re.compile(
    r'\(pin ([\w_]+) \S+\s+\(at (-?[\d.]+) (-?[\d.]+) (\d+)\)'
    r'.*?\(name "([^"]*)".*?\(number "([^"]*)"', re.S
)
ITEMS = []
LOCAL = {}


def uid(tag):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "ara-schematic/" + tag))


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def prop(name, value, x=0, y=0, hidden=False):
    hide = " (hide yes)" if hidden else ""
    return f'(property {quote(name)} {quote(value)} (at {x:g} {y:g} 0) (effects (font (size 1.016 1.016)){hide}))'


@cache
def library_symbol(lib_id):
    """Extract one top-level symbol, flattening KiCad's same-library aliases."""
    lib, name = lib_id.split(":")
    if lib == "ara":
        return LOCAL[name]
    source = (LIB / "symbols" / f"{lib}.kicad_sym").read_text()
    block = '(symbol "' + name + '"' + source.split(f'\n\t(symbol "{name}"', 1)[1].split('\n\t)', 1)[0] + ')'
    parent = re.search(r'\(extends "([^"]+)"\)', block)
    if parent:
        base_name = parent[1]
        base = library_symbol(f"{lib}:{base_name}")
        properties = {}
        for variant in (base, block):
            for field in re.finditer(r'^\t\t\(property "([^"]+)".*?^\t\t\)', variant, re.M | re.S):
                properties[field[1]] = field[0]
        base = re.sub(r'^\t\t\(property .*?^\t\t\)\n', '', base, flags=re.M | re.S)
        base = re.sub(r'\(symbol "' + re.escape(base_name) + r'(?="|_\d)', f'(symbol "{name}', base)
        block = base.replace(f'(symbol "{name}"\n', f'(symbol "{name}"\n' + '\n'.join(properties.values()) + '\n', 1)
    return block


def local_ic(name, ref, fp, source, left, right):
    """Build a rectangular project-library symbol with the supplied pin table."""
    half = 1.27 * max(len(left), len(right))
    pins = []
    for side, entries in ((-1, left), (1, right)):
        for i, (number, signal, kind) in enumerate(entries):
            y = (max(len(left), len(right)) - 1 - 2 * i) * 1.27
            pins.append(
                f'(pin {kind} line (at {side * 12.7:g} {y:g} {0 if side < 0 else 180})'
                f' (length 2.54) (name "{signal}" (effects (font (size 1 1))))'
                f' (number "{number}" (effects (font (size 1 1)))))'
            )
    LOCAL[name] = f'''(symbol "{name}"
      (pin_names (offset 0.508)) (in_bom yes) (on_board yes)
      {prop("Reference", ref, 0, half + 4)}
      {prop("Value", name, 0, half + 2)}
      {prop("Footprint", fp, hidden=True)}
      {prop("Datasheet", source, hidden=True)}
      (symbol "{name}_0_1" (rectangle (start -10.16 {half:g}) (end 10.16 {-half:g})
        (stroke (width 0.254) (type default)) (fill (type background))))
      (symbol "{name}_1_1" {" ".join(pins)}))'''
    return f"ara:{name}"


def add(ref, symbol, value, fp, xy, nets, code="", field_offset=None):
    pins = {n: (kind, float(x), float(y), int(angle), name)
            for kind, x, y, angle, name, n in PIN.findall(library_symbol(symbol))}
    nets = {str(n): net for n, net in nets.items()}
    assert pins and nets.keys() <= pins.keys(), (ref, nets.keys() - pins.keys())
    if fp:
        lib, name = fp.split(":")
        root = HERE if lib == "ara" else LIB / "footprints"
        path = root / f"{lib}.pretty" / f"{name}.kicad_mod"
        pads = set(re.findall(r'\(pad "([^"]+)"', path.read_text()))
        assert pads - {""} == pins.keys(), (ref, pads - pins.keys(), pins.keys() - pads)
    ITEMS.append((ref, symbol, value, fp, xy, nets, code, pins, field_offset))


R0402 = "Resistor_SMD:R_0402_1005Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
TP = "TestPoint:TestPoint_Pad_1.5x1.5mm"
DIODE = "Diode_SMD:D_SOD-123"
MOSFET = "Package_TO_SOT_SMD:SOT-323_SC-70"
SWITCH = "ara:SKRTLAE010"
USB_FP = "ara:TYPE-C_16PIN_2MD_073"
GAUGE_FP = "ara:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm"
MIC_FP = "ara:TDK_T5838_LGA-7_3.5x2.65mm"

# Analog Devices MAX17048/MAX17049 rev. 7, Pin/Bump Descriptions, TDFN column.
GAUGE = local_ic("MAX17048", "U", GAUGE_FP,
                 "https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf",
                 [(2, "CELL", "passive"), (3, "VDD", "power_in"), (1, "CTG", "passive"),
                  (4, "GND", "power_in"), (9, "EP", "passive")],
                 [(8, "SDA", "bidirectional"), (7, "SCL", "input"),
                  (5, "ALRT", "open_collector"), (6, "QSTRT", "input")])

# TDK DS-000383 v1.1, §3.1 Table 10, Pin Function Descriptions.
MIC = local_ic("T5838", "MK", MIC_FP,
               "https://www.mouser.lt/datasheet/2/400/DS_000383_T5838_Datasheet_v1_1-3217881.pdf",
               [(7, "VDD", "power_in"), (6, "CLK", "input"), (2, "SELECT", "input"),
                (5, "THSEL", "input"), (3, "GND", "power_in")],
               [(1, "DATA", "output"), (4, "WAKE", "output")])

# Texas Instruments SCES879A, §4 Table 4-1, RSW UQFN pin functions.
SHIFT_FP = "Package_DFN_QFN:Texas_RSW0010A_UQFN-10_1.4x1.8mm_P0.4mm"
SHIFT = local_ic("SN74AXC2T245", "U", SHIFT_FP,
                 "https://www.ti.com/lit/ds/symlink/sn74axc2t245.pdf",
                 [(7, "VCCA", "power_in"), (8, "A1", "input"), (9, "A2", "output"),
                  (10, "DIR1", "input"), (1, "DIR2", "input")],
                 [(6, "VCCB", "power_in"), (5, "B1", "output"), (4, "B2", "input"),
                  (2, "~{OE}", "input"), (3, "GND", "power_in")])

# Raytac MDBT50Q-1MV2 vK, §2.5. Numbers are module lands, not SoC balls.
RAYTAC = ("https://cdn.sparkfun.com/assets/4/7/4/3/8/"
          "_nRF52840__MDBT50Q-1MV2___MDBT50Q-P1MV2_Ver.K_spec.pdf")
MCU_FP = "ara:Raytac_MDBT50Q"
MODULE_PINS = (
    "GND GND P1.10 P1.11 P1.12 P1.13 P1.14 P1.15 P0.03 P0.29 P0.02 P0.31 P0.28 P0.30 "
    "GND P0.27 XL1 XL2 P0.26 P0.04 P0.05 P0.06 P0.07 P0.08 P1.08 P1.09 P0.11 VDD P0.12 "
    "VDDH DCCH VBUS GND D- D+ P0.14 P0.13 P0.16 P0.15 P0.18/nRESET P0.17 P0.19 P0.21 "
    "P0.20 P0.23 P0.22 P1.00 P0.24 P0.25 P1.02 SWDIO NFC1 SWDCLK NFC2 GND "
    "P1.04 P1.06 P1.07 P1.05 P1.03 P1.01"
).split()
MCU_NETS = {
    1: GND, 2: GND, 15: GND, 33: GND, 55: GND, 28: V33, 30: V33, 32: VBUS,
    17: "XTAL_32K_P", 18: "XTAL_32K_N", 34: "USB_D-", 35: "USB_D+",
    40: "nRESET", 51: "SWDIO", 53: "SWDCLK",
    16: "MIC_CLK", 19: "MIC_DATA", 20: "MIC_THSEL", 21: "MIC_WAKE",
    22: "AMP_BCLK", 23: "AMP_LRCLK", 24: "AMP_DIN", 25: "AMP_EN",
    26: "EPD_SCK", 27: "EPD_MOSI", 29: "EPD_CS", 36: "EPD_DC",
    37: "EPD_RST", 38: "EPD_BUSY", 39: "GAUGE_SCL", 41: "GAUGE_SDA",
    42: "PWR_HOLD", 43: "PWR_BTN_SENSE", 44: "CHRG", 46: "STDBY",
    47: "BTN_TALK", 48: "BTN_STOP", 49: "BTN_MENU", 50: "GAUGE_ALRT",
}
power = {"GND", "VDD", "VDDH", "VBUS"}
pins = [(i, name, "power_in" if name in power else
         "bidirectional" if name.startswith(("P", "D", "SWD")) and name != "DCCH" else "passive")
        for i, name in enumerate(MODULE_PINS, 1)]
MCU = local_ic("MDBT50Q-1MV2", "U", MCU_FP, RAYTAC, pins[:31], pins[31:])
HAND_FIT = {"U1", "MK1", "J2"}
RESISTORS = {"1M": "C26083", "2R2": "C327251", "5.1k 1%": "C25905", "6.8k 1%": "C25917",
             "4.7k": "C25900", "100k": "C25741", "634k 1%": "C270588", "27R": "C25100"}
CAPACITORS = {(C0402, "100n X7R"): "C1525", (C0402, "1u / 25V"): "C52923",
              (C0402, "9.1p C0G"): "C64366"}

# Locations are in schematic millimetres. Each block occupies its own region.
def resistor(n, val, xy, a, b):
    add(f"R{n}", "Device:R", val, R0402, xy, {1: a, 2: b}, RESISTORS[val])


def cap(n, val, xy, a, b=GND, fp=C0402, code=""):
    add(f"C{n}", "Device:C", val, fp, xy, {1: a, 2: b}, code or CAPACITORS[fp, val])


def diode(n, xy, anode, cathode):
    add(f"D{n}", "Diode:MBR0530", "MBR0530T1G", DIODE, xy, {1: cathode, 2: anode}, "C82046")


def test(n, xy, net):
    add(f"TP{n}", "Connector:TestPoint", net, TP, xy, {1: net})


def mosfet(n, xy, gate, source, drain):
    add(f"Q{n}", "Transistor_FET:Si1308EDL", "Si1308EDL", MOSFET, xy,
        {1: gate, 2: source, 3: drain}, "C469327")


def circuit():
    add("U1", MCU, "MDBT50Q-1MV2", MCU_FP, (69.85, 67.31), MCU_NETS, "C5118826", -44.45)
    cap(14, "10u / 10V", (53.34, 128.27), V33, fp=C0603, code="C19702")
    cap(15, "100n X7R", (83.82, 128.27), V33)
    cap(13, "100n X7R", (114.3, 128.27), VBUS)
    for n, net in enumerate(("SWDIO", "SWDCLK", "nRESET", V33, GND), 3):
        test(n, (20.32 + (n - 3) * 25.4, 147.32), net)
    add("Y1", "Device:Crystal", "32.768 kHz X1A0001410001",
        "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm", (45.72, 177.8),
        {1: "XTAL_32K_P", 2: "XTAL_32K_N"}, "C94674")
    cap(16, "9.1p C0G", (25.4, 196.85), "XTAL_32K_P")
    cap(17, "9.1p C0G", (63.5, 196.85), "XTAL_32K_N")

    add("J1", "Connector:USB_C_Receptacle_USB2.0_16P", "TYPE-C 16PIN 2MD(073)",
        USB_FP,
        (157.48, 48.26), {**dict.fromkeys(("A1", "A12", "B1", "B12", "SH"), GND),
                          **dict.fromkeys(("A4", "A9", "B4", "B9"), VBUS),
                          "A5": "CC1", "B5": "CC2", "A6": "USB_CONN_D+", "B6": "USB_CONN_D+",
                          "A7": "USB_CONN_D-", "B7": "USB_CONN_D-"}, "C2765186", -22.86)
    resistor(4, "5.1k 1%", (147.32, 83.82), "CC1", GND)
    resistor(5, "5.1k 1%", (180.34, 83.82), "CC2", GND)
    resistor(16, "27R", (147.32, 99.06), "USB_CONN_D-", "USB_D-")
    resistor(17, "27R", (180.34, 99.06), "USB_CONN_D+", "USB_D+")
    add("J2", "Connector_Generic_MountingPin:Conn_01x02_MountingPin", "S2B-PH-SM4-TB",
        "Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal",
        (281.94, 49.53), {1: VBAT, 2: GND}, "C295747", -7.62)
    add("U2", "Battery_Management:TP4056-42-ESOP8", "TP4056",
        "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm",
        (241.3, 48.26), {1: GND, 2: "CHG_PROG", 3: GND, 4: VBUS, 5: VBAT,
                        6: "STDBY", 7: "CHRG", 8: VBUS, 9: GND}, "C382139", -17.78)
    resistor(6, "6.8k 1%", (218.44, 83.82), "CHG_PROG", GND)
    cap(18, "10u / 10V", (251.46, 83.82), VBUS, fp=C0603, code="C19702")
    cap(19, "10u / 10V", (284.48, 83.82), VBAT, fp=C0603, code="C19702")

    add("U3", GAUGE, "MAX17048G+T10", GAUGE_FP, (168.91, 123.19),
        {1: GND, 2: VBAT, 3: VBAT, 4: GND, 5: "GAUGE_ALRT", 6: GND,
         7: "GAUGE_SCL", 8: "GAUGE_SDA", 9: GND}, "C2682616", -9.525)
    resistor(7, "4.7k", (148.59, 154.94), V33, "GAUGE_SDA")
    resistor(8, "4.7k", (182.88, 154.94), V33, "GAUGE_SCL")
    cap(20, "100n X7R", (163.83, 177.8), VBAT)

    add("U5", "Regulator_Linear:AP2112K-3.3", "AP2112K-3.3TRG1",
        "Package_TO_SOT_SMD:SOT-23-5", (255.27, 119.38),
        {1: VBAT, 2: GND, 3: "LDO_EN", 5: V33}, "C51118", -10.16)
    cap(21, "1u / 25V", (283.21, 119.38), VBAT)
    cap(22, "1u / 25V", (309.88, 119.38), V33)
    add("SW1", "ara:SKRTLAE010", "SKRTLAE010 Power", SWITCH, (238.76, 146.05),
        {1: VBAT, 2: "PWR_PRESS", "MP": GND}, "C110293")
    diode(4, (275.59, 146.05), "PWR_PRESS", "LDO_EN")
    diode(5, (313.69, 146.05), "PWR_HOLD", "LDO_EN")
    resistor(9, "100k", (280.67, 171.45), "LDO_EN", GND)
    resistor(10, "100k", (241.3, 171.45), "PWR_PRESS", GND)
    mosfet(2, (240.03, 194.31), "PWR_PRESS", GND, "PWR_BTN_SENSE")
    resistor(11, "100k", (313.69, 171.45), "PWR_HOLD", GND)
    for n, (name, net) in enumerate((("Talk", "BTN_TALK"), ("Stop", "BTN_STOP"), ("Menu", "BTN_MENU")), 2):
        add(f"SW{n}", "ara:SKRTLAE010", f"SKRTLAE010 {name}", SWITCH,
            (25.4 + (n - 2) * 38.1, 237.49), {1: GND, 2: net, "MP": GND}, "C110293")

    add("MK1", MIC, "MMICT5838-00-012", MIC_FP, (46.99, 281.94),
        {1: "MIC_DATA_1V8", 2: V18, 3: GND, 4: "MIC_WAKE_1V8", 5: "MIC_THSEL_1V8", 6: "MIC_CLK_1V8", 7: V18}, field_offset=-9.525)
    cap(23, "100n X7R", (88.9, 281.94), V18)
    add("U6", "Regulator_Linear:AP2112K-1.8", "AP2112K-1.8TRG1",
        "Package_TO_SOT_SMD:SOT-23-5", (43.18, 342.9),
        {1: V33, 2: GND, 3: V33, 5: V18}, "C176944", -10.16)
    add("U7", SHIFT, "SN74AXC2T245RSWR", SHIFT_FP, (46.99, 309.88),
        {1: GND, 2: GND, 3: GND, 4: "MIC_DATA_1V8", 5: "MIC_CLK_1V8",
         6: V18, 7: V33, 8: "MIC_CLK", 9: "MIC_DATA", 10: V33}, "C1882550", -9.525)
    cap(26, "1u / 25V", (78.74, 342.9), V33)
    cap(27, "1u / 25V", (104.14, 342.9), V18)
    cap(28, "100n X7R", (92.71, 304.8), V33)
    cap(29, "100n X7R", (92.71, 323.85), V18)
    resistor(14, "100k", (130.81, 342.9), "MIC_CLK", GND)
    add("U8", SHIFT, "SN74AXC2T245RSWR", SHIFT_FP, (241.3, 342.9),
        {1: GND, 2: GND, 3: GND, 4: "MIC_WAKE_1V8", 5: "MIC_THSEL_1V8",
         6: V18, 7: V33, 8: "MIC_THSEL", 9: "MIC_WAKE", 10: V33}, "C1882550", -9.525)
    cap(30, "100n X7R", (281.94, 342.9), V33)
    cap(31, "100n X7R", (309.88, 342.9), V18)
    resistor(15, "100k", (350.52, 342.9), "MIC_THSEL", GND)
    add("U4", "Audio:MAX98357A", "MAX98357AETE+T",
        "Package_DFN_QFN:TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm",
        (153.67, 259.08), {1: "AMP_DIN", 2: VBAT, 3: GND, 4: "AMP_SD_MODE",
                          7: VBAT, 8: VBAT, 9: "SPK_P", 10: "SPK_N", 11: GND,
                          14: "AMP_LRCLK", 15: GND, 16: "AMP_BCLK", 17: GND},
        "C910544", -20.32)
    resistor(12, "634k 1%", (138.43, 293.37), "AMP_EN", "AMP_SD_MODE")
    resistor(13, "100k", (168.91, 293.37), "AMP_EN", GND)
    cap(24, "10u / 10V", (138.43, 313.69), VBAT, fp=C0603, code="C19702")
    cap(25, "100n X7R", (168.91, 313.69), VBAT)
    test(1, (199.39, 252.73), "SPK_P")
    test(2, (199.39, 270.51), "SPK_N")

    # GDEY0213B74 §5 and §12. J3 pad = 25 minus the FPC pin.
    epd = {2: "EPD_GDR", 3: "EPD_RESE", 5: "EPD_VSH2", 8: GND, 9: "EPD_BUSY",
           10: "EPD_RST", 11: "EPD_DC", 12: "EPD_CS", 13: "EPD_SCK", 14: "EPD_MOSI",
           15: V33, 16: V33, 17: GND, 18: "EPD_VDD", 20: "EPD_VSH1", 21: "EPD_PREVGH",
           22: "EPD_VSL", 23: "EPD_PREVGL", 24: "EPD_VCOM"}
    add("J3", "Connector_Generic_MountingPin:Conn_01x24_MountingPin", "FH12A-24S-0.5SH(55)",
        "Connector_FFC-FPC:Hirose_FH12-24S-0.5SH_1x24-1MP_P0.50mm_Horizontal",
        (261.62, 260.35), {25 - n: net for n, net in epd.items()}, "C506794", -34.29)
    add("L1", "Device:L", "47uH CKCS4030-47uH/M", "Inductor_SMD:L_Cenker_CKCS4030",
        (313.69, 237.49), {1: V33, 2: "EPD_SW"}, "C354593")
    mosfet(1, (350.52, 237.49), "EPD_GDR", "EPD_RESE", "EPD_SW")
    resistor(1, "1M", (382.27, 237.49), "EPD_GDR", GND)
    resistor(2, "2R2", (408.94, 237.49), "EPD_RESE", GND)
    diode(1, (314.96, 256.54), "EPD_PREVGL", "EPD_CP")
    diode(2, (356.87, 256.54), "EPD_CP", GND)
    diode(3, (400.05, 256.54), "EPD_SW", "EPD_PREVGH")
    boost_caps = ((2, "EPD_VSH2", GND), (3, "EPD_SW", "EPD_CP"), (4, V33, GND),
                    (5, "EPD_PREVGH", GND), (6, V33, GND), (7, "EPD_VDD", GND),
                    (9, "EPD_VSH1", GND), (10, "EPD_VSL", GND), (11, "EPD_PREVGL", GND),
                    (12, "EPD_VCOM", GND))
    for i, (n, a, b) in enumerate(boost_caps):
        bulk = n in (3, 4)
        cap(n, "4u7 / 25V" if bulk else "1u / 25V",
            (307.34 + 25.4 * (i % 5), 279.4 + 19.05 * (i // 5)),
            a, b, C0603, "C69335" if bulk else "C5673")

    for i, net in enumerate((GND, VBUS), 1):
        add(f"#FLG0{i}", "power:PWR_FLAG", "PWR_FLAG", "", (340.36 + i * 22.86, 45.72), {1: net})

# Alps SKRTLAE010 product drawing, circuit diagram: one normally open contact.
# KiCad's exact Alps land pattern identifies the two contacts as 1/2 and the
# mechanical lugs as MP. Its generic shielded switch supplies the switch glyph.
LOCAL["SKRTLAE010"] = (library_symbol("Switch:SW_Push_Shielded")
                     .replace("SW_Push_Shielded", "SKRTLAE010").replace('"SH"', '"MP"')
                     .replace('(property "Footprint" ""', f'(property "Footprint" "{SWITCH}"'))


def write_mic_footprint():
    # TDK DS-000383 v1.1, §9 Figs. 32/33 and §11 Fig. 34. Use top view
    # (Fig. 3), with pin 1 upper right, and the acoustic port as the origin.
    # The four large terminals are at the right of the annulus in this view.
    from math import asin, cos, pi, sin

    body_left, body_right = -1.04, 2.46
    bounds = [(body_left, -1.325, body_right, 1.325, "F.Fab", 0.1),
              (body_left - 0.25, -1.575, body_right + 0.25, 1.575, "F.CrtYd", 0.05)]
    name = MIC_FP.split(":")[1]
    footprint = [f'''(footprint "{name}"
      (version 20260206) (generator gen_schematic)
      (layer "F.Cu") (attr smd)
      (descr "TDK DS-000383 v1.1, Figures 32-34; origin at acoustic port")
      (property "Reference" "REF**" (at 0.71 -2.35 0) (layer "F.SilkS")
        (effects (font (size 0.8 0.8) (thickness 0.12))))
      (property "Value" "{name}" (at 0.71 2.45 0) (layer "F.Fab")
        (effects (font (size 0.8 0.8) (thickness 0.12))))
      (fp_circle (center 2.57 -1.48) (end 2.65 -1.48)
        (stroke (width 0.12) (type default)) (fill yes) (layer "F.SilkS"))''']
    for x1, y1, x2, y2, layer, width in bounds:
        footprint.append(f'(fp_rect (start {x1:g} {y1:g}) (end {x2:g} {y2:g})'
                         f' (stroke (width {width:g}) (type default)) (fill no) (layer "{layer}"))')
    for number, x, y, w, h in (
        (1, 2.074, -0.8375, 0.522, 0.725), (2, 1.252, -0.8375, 0.522, 0.725),
        (4, -0.74, -1.025, 0.30, 0.30), (5, -0.74, 1.025, 0.30, 0.30),
        (6, 1.252, 0.8375, 0.522, 0.725), (7, 2.074, 0.8375, 0.522, 0.725),
    ):
        footprint.append(f'(pad "{number}" smd rect (at {x:g} {y:g}) (size {w:g} {h:g})'
                         ' (layers "F.Cu" "F.Mask"))')
        wide = w > 0.3
        paste_w, paste_h = (0.422, 0.625) if wide else (0.27, 0.27)
        footprint.append(f'(pad "" smd rect (at {x:g} {y:g}) (size {paste_w:g} {paste_h:g})'
                         ' (layers "F.Paste"))')
    footprint.append('''(pad "3" smd custom (at 0.6625 0) (size 0.2 0.2)
      (layers "F.Cu" "F.Mask") (options (clearance outline) (anchor circle))
      (primitives (gr_circle (center -0.6625 0) (end 0 0) (width 0.3) (fill no))))
      (pad "" np_thru_hole circle (at 0 0) (size 0.5 0.5) (drill 0.5) (layers "*.Cu" "*.Mask"))''')
    # Four annular apertures with 0.1 mm gaps centered on both axes.
    for quadrant in range(4):
        start = quadrant * pi / 2
        anchor_x = 0.6375 * cos(start + pi / 4)
        anchor_y = 0.6375 * sin(start + pi / 4)
        points = []
        for radius, direction in ((0.7625, 1), (0.5125, -1)):
            trim = asin(0.05 / radius)
            for i in range(17):
                local_angle = trim + (pi / 2 - 2 * trim) * i / 16
                angle = start + (local_angle if direction == 1 else pi / 2 - local_angle)
                points.append(f"(xy {radius * cos(angle) - anchor_x:.6f} "
                              f"{radius * sin(angle) - anchor_y:.6f})")
        footprint.append(f'(pad "" smd custom (at {anchor_x:.6f} {anchor_y:.6f}) (size 0.15 0.15)'
                         ' (layers "F.Paste") (options (clearance outline) (anchor circle))'
                         f' (primitives (gr_poly (pts {" ".join(points)}) (width 0) (fill yes))))')
    path = HERE / "ara.pretty" / f"{name}.kicad_mod"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(footprint) + "\n)\n")


def render_symbol(item):
    ref, lib_id, value, fp, (x, y), nets, code, pins, field_y = item
    pads = " ".join(f'(pin "{pin}" (uuid "{uid(ref + "/" + pin)}"))' for pin in pins)
    if field_y is None:
        # Keep fields clear of labels above vertical pins.
        field_y = -12.7 if lib_id in {"Device:R", "Device:C", "Device:L", "Transistor_FET:Si1308EDL"} else -8.89
    instance = f'''(symbol (lib_id "{lib_id}") (at {x:g} {y:g} 0) (unit 1)
      (in_bom yes) (on_board yes) (dnp {"yes" if ref in HAND_FIT else "no"}) (uuid "{uid(ref)}")
      {prop("Reference", ref, x, y + field_y, ref.startswith("#"))}
      {prop("Value", value, x, y + field_y + 1.524, ref.startswith("#"))}
      {prop("Footprint", fp, x, y, True)}
      {prop("LCSC", code, x, y, True)}
      {pads}
      (instances (project "ara" (path "/{uid("sheet")}" (reference "{ref}") (unit 1)))))'''
    nodes = {}
    for number, (_, px, py, angle, _) in pins.items():
        coord = (round(x + px, 5), round(y - py, 5))
        net = nets.get(number)
        if coord in nodes:
            assert nodes[coord][0] == net, (ref, number, nodes[coord], net)
        nodes[coord] = net, angle, number
    yield instance
    for (px, py), (net, angle, number) in nodes.items():
        tag = f"{ref}/{number}"
        if net is None:
            yield f'(no_connect (at {px:g} {py:g}) (uuid "{uid(tag + "/nc")}"))'
            continue
        dx, dy = {0: (-1, 0), 90: (0, 1), 180: (1, 0), 270: (0, -1)}[angle]
        lx, ly = px + 2.54 * dx, py + 2.54 * dy
        # Left-pointing labels read towards the pin; vertical-pin labels are
        # horizontal and offset vertically by the wire.
        orientation = 180 if dx < 0 else 0
        yield (f'(wire (pts (xy {px:g} {py:g}) (xy {lx:g} {ly:g}))'
               f' (stroke (width 0) (type default)) (uuid "{uid(tag + "/wire")}"))')
        yield (f'(label "{net}" (at {lx:g} {ly:g} {orientation})'
               f' (effects (font (size 1.016 1.016)) (justify {"right" if dx < 0 else "left"} bottom))'
               f' (uuid "{uid(tag + "/label")}"))')


def write_locating_peg_footprints():
    """Trim copper toward locating pegs for the board's 0.20 mm drill clearance."""
    footprints = (
        (SWITCH, "Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010",
         {"1": {(-1.225, -0.9): (-1.145, -0.9, 0.59, 1.8),
                (1.225, -0.9): (1.145, -0.9, 0.59, 1.8)},
          "MP": {(-1.85, 1.05): (-1.85, 1.085, 1.3, 0.83),
                 (1.85, 1.05): (1.85, 1.085, 1.3, 0.83)}}),
        (USB_FP, "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
         {n: {(x, -3.68): (x, -3.705, 0.6, 1.1)}
          for n, x in (("A1", -3.2), ("A12", 3.2), ("B1", 3.2), ("B12", -3.2))}),
    )
    for local, original, changes in footprints:
        lib, name = original.split(":")
        local_name = local.split(":")[1]
        source = (LIB / "footprints" / f"{lib}.pretty" / f"{name}.kicad_mod").read_text()
        source = source.replace(f'(footprint "{name}"', f'(footprint "{local_name}"', 1)

        def trim(match):
            number, x, y = match.group(1, 2, 3)
            geometry = changes.get(number, {}).pop((float(x), float(y)), None)
            if geometry is None:
                return match[0]
            x, y, w, h = geometry
            return f'(pad "{number}" smd roundrect\n\t\t(at {x:g} {y:g})\n\t\t(size {w:g} {h:g})'

        source = re.sub(r'\(pad "([^"]+)" smd roundrect\s+\(at ([\d.-]+) ([\d.-]+)\)'
                        r'\s+\(size [^)]*\)', trim, source)
        assert not any(changes.values()), (local, changes)
        if local == SWITCH:
            # Leave placement room beside SW2 while enclosing its tabs and body.
            source = source.replace("-2.83", "-2.64").replace(" 2.83", " 2.64")
        (HERE / "ara.pretty" / f"{local_name}.kicad_mod").write_text(source)


def write_module_footprint():
    name = MCU_FP.split(":")[1]
    source = (LIB / "footprints" / "RF_Module.pretty" / f"{name}.kicad_mod").read_text()
    # The two antenna-end silk corners overhang the board.
    source = re.sub(r'\(fp_line\s+\(start [^)]*\)\s+\(end [^)]*\).*?\n\t\)',
                    lambda m: "" if '"F.SilkS"' in m[0] and "-7.85" in m[0] else m[0],
                    source, flags=re.S)
    (HERE / "ara.pretty" / f"{name}.kicad_mod").write_text(source)


def write_gauge_footprint():
    name = GAUGE_FP.split(":")[1]
    source = (LIB / "footprints" / "Package_DFN_QFN.pretty" / f"{name}.kicad_mod").read_text()
    # Offset the pin-1 triangle to clear the SW2 locating-hole mask opening.
    old = ("(xy -0.99 -1.14)", "(xy -1.13 -1.33)", "(xy -0.85 -1.33)")
    new = ("(xy -1.37 -1.06)", "(xy -1.51 -1.25)", "(xy -1.23 -1.25)")
    for original, shifted in zip(old, new):
        assert original in source
        source = source.replace(original, shifted, 1)
    (HERE / "ara.pretty" / f"{name}.kicad_mod").write_text(source)


def write():
    write_module_footprint()
    write_gauge_footprint()
    write_mic_footprint()
    write_locating_peg_footprints()
    circuit()
    refs = [item[0] for item in ITEMS]
    assert len(set(refs)) == len(refs)
    counts = Counter(net for ref, _, _, _, _, nets, *_ in ITEMS
                     if not ref.startswith("#") for net in nets.values())
    assert all(n >= 2 for n in counts.values()), [net for net, n in counts.items() if n < 2]

    symbols = [library_symbol(s).replace(f'(symbol "{s.split(":")[1]}"', f'(symbol "{s}"', 1)
               for s in sorted({item[1] for item in ITEMS})]
    headings = [(15.24, 13.97, "MCU AND PROGRAMMING"), (15.24, 163.83, "RTC CRYSTAL"),
                (137.16, 13.97, "USB DEVICE"), (212.09, 13.97, "CHARGER AND CELL"),
                (137.16, 105.41, "FUEL GAUGE"), (218.44, 99.06, "3.3 V AND SOFT LATCH"),
                (15.24, 217.17, "BUTTONS"), (15.24, 260.35, "PDM MICROPHONE"),
                (130.81, 227.33, "I2S AMPLIFIER"), (229.87, 212.09, "DISPLAY AND BOOST")]
    body = [f'(text "{title}" (at {x:g} {y:g} 0) (effects (font (size 1.778 1.778)'
            f' (bold yes)) (justify left)) (uuid "{uid(title)}"))' for x, y, title in headings]
    for item in ITEMS:
        body.extend(render_symbol(item))
    schematic = f'''(kicad_sch (version 20260101) (generator gen_schematic)
      (uuid "{uid("sheet")}") (paper "A2")
      (title_block (title "ARA") (rev "2.1"))
      (lib_symbols {"\n".join(symbols)})
      {"\n".join(body)}
      (sheet_instances (path "/" (page "1"))))
'''
    (HERE / "ara.kicad_sch").write_text(schematic)
    (HERE / "ara.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20251024) (generator gen_schematic)\n'
        + "\n".join(LOCAL.values()) + "\n)\n"
    )
    for kind, library in (("sym", "ara.kicad_sym"), ("fp", "ara.pretty")):
        (HERE / f"{kind}-lib-table").write_text(
            f'({kind}_lib_table (version 7)\n'
            f'  (lib (name "ara") (type "KiCad") (uri "${{KIPRJMOD}}/{library}")'
            ' (options "") (descr "ARA project library")))\n'
        )
    print(f"{len(refs)} symbols, {len(counts)} nets")


if __name__ == "__main__":
    write()
