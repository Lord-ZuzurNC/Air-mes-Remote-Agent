#!/usr/bin/env python3
"""Writes ara.kicad_pcb directly (no pcbnew / IPC API needed).

Board coordinates = rev 2.1 case coordinates + (OX, OY).
F.Cu is the component side, which faces the BACK of the device, so the board
is drawn as seen from the back: CAD +X is right, CAD +Y is down.

Run:  python3 gen_floorplan.py && kicad-cli pcb drc --schematic-parity ara.kicad_pcb
"""
import json
import math
import re
import uuid
from pathlib import Path

LIB = Path("/usr/share/kicad/footprints")
HERE = Path(__file__).resolve().parent
OUT = HERE / "ara.kicad_pcb"
OX, OY = 97.5, 100.0  # CAD origin (case centre) on the sheet

# --- rev 2.1 case envelopes ---
C = 40.9                                      # cav_l / 2
PCB_X0, PCB_X1, PCB_HW = -C + 0.25, 39.3, 14.65  # outline, half width
FPC_Y = 0.2                                   # display tail centre (panel drawing: 8.15 + 6.25 from the pin-1 edge)
PANEL_X0 = -C + 6.0                           # display bottom end (fpc_fold)
SLOT = (PANEL_X0 - 2.2, FPC_Y - 7.0, PANEL_X0 + 0.5, FPC_Y + 7.0)  # tail drops through here to J3
J3_MOUTH = PANEL_X0 + 5.7                     # fpc_run
TAIL = (SLOT[2], FPC_Y - 6.25, J3_MOUTH - 0.5, FPC_Y + 6.25)  # tail runs 1.0-1.3 mm under the board, slot to J3 courtyard
POSTS, POST_R = [(-C + 3.5, 10.5), (-C + 3.5, -10.5)], 2.2  # bezel screw posts pass through
BOSS_R = 3.3                                  # Ø6.0 boss plus 0.3 mm radial clearance
BOSS_HEIGHT_LIMIT = 1.5                       # boss stops 1.8 mm below F.Cu
LEDGE_Y = 13.7                                # |y| beyond this rests on the shell ledge
BATT = (-10.7, -10.0, 19.3, 10.0)             # 0.3 mm under the board: no parts
BATT_PCM = 2.0                                # kept clear below z 5.6 past the cell's -X end (protection board, leads)
SPK = (-C + 5.8, -10.0, -C + 19.8, 10.0)      # on the case floor, 4.1 mm under the board
DISP = (PANEL_X0, -14.6, PANEL_X0 + 59.2, 14.6)  # other side of the board
ANT_X0 = PCB_X1 - 3.75                       # all-layer radio keep-out across the board
SWD_PADS = {"TP3", "TP4", "TP5", "TP6", "TP7"}
PLUG = (-20.6, 0.3, -12.7, 3.5)               # mated JST-PH plug and lead bend, from J2's courtyard (mouth at y 4.2) down

# Ref -> case X, Y, KiCad CCW rotation. The netlist supplies all electrical data.
PARTS = {
    # Mechanical datums: module antenna base, acoustic port, connector mouths, wall buttons.
    "U1": (PCB_X1 - 7.75, 0, 270),
    "MK1": (-C + 2.025, 0, 270),
    "J1": (-16.25, -15.9 + 3.675, 180),
    "J2": (-16.65, 8.6, 180),
    "J3": (J3_MOUTH + 4.4, FPC_Y, 270),
    "TP1": (-C + 2.025, 7.1, 0),
    "TP2": (-39.4, -7.25, 0),
    "SW1": (8, 12.55, 0),
    "SW2": (-8, 12.55, 0),
    "SW3": (8, -12.55, 180),
    "SW4": (-8, -12.55, 180),
    # Charger beside USB-C and fuel gauge beside SW2.
    "R4": (-15.2, -6.9, 180),
    "R5": (-18.2, -6.9, 180),
    "U2": (-14.9, -3.22, 180),
    "R6": (-11.69, 3.0, 0),
    "C18": (-12.58, -6.69, 180),
    "C19": (-20.2, -5.7, 180),
    "U3": (-4.10, 11.8, 90),
    "C20": (-2.28, 10.92, 90),
    "R7": (-11.4, 8.85, 90),
    "R8": (-11.45, 6.9, 270),
    # Latch in the strip alongside SW1.
    "U5": (2.6, 11.88, 0),
    "C21": (-0.55, 11.51, 180),
    "C22": (-2.38, 12.75, 90),
    "D4": (15.83, 11.3, 0),
    "D5": (1.5, -12, 180),
    "Q2": (19.75, 11.3, 0),
    "R9": (-0.57, 12.53, 180),
    "R10": (16.3, 13.1, 180),
    "R11": (-0.75, 10.53, 0),
    # Module bypass and crystal directly beyond the non-antenna end.
    "Y1": (22.05, -3.0, 90),
    "C16": (19.95, -4.65, 90),
    "C17": (19.95, -1.35, 270),
    "C14": (22.45, 2.82, 90),
    "C15": (22.6, 0.3, 90),
    "C13": (22.45, 5.35, 90),
    "R16": (25.38, 7.0, 90),
    "R17": (26.5, 7.0, 90),
    # Probe row on the display side. Reachable before fitting the display.
    "TP3": (23, 10.3, 0),
    "TP4": (25.54, 10.3, 0),
    "TP5": (28.08, 10.3, 0),
    "TP6": (30.62, 10.3, 0),
    "TP7": (33.16, 10.3, 0),
    # PDM and speaker circuitry around the bottom end of the board.
    "U6": (-32.75, -10.35, 0),
    "U7": (-38.88, -4.56, 90),
    "U8": (-38.85, 4.05, 270),
    "C23": (-37.64, -2.22, 90),
    "C26": (-33.9, -12.7, 180),
    "C27": (-31.9, -12.7, 0),
    "C28": (-39.5, -1.9, 180),
    "C29": (-37.63, -7.33, 90),
    "C30": (-40.13, 9.35, 90),
    "C31": (-40.13, 11.30, 90),
    "R14": (26.5, -7.5, 90),
    "R15": (24.5, -7.5, 90),
    "U4": (-28.4, -11.35, 90),
    "C24": (-25.45, -12.15, 270),
    "C25": (-23.28, -9.52, 180),
    "R12": (-25.16, -9.83, 180),
    "R13": (-20.8, -6.9, 180),
    # E-paper converter: SW pads face the space between L1 and Q1.
    "L1": (-31.47, 11.51, 0),
    "Q1": (-27.46, 10.43, 180),
    "C3": (-27.44, 12.38, 0),
    "D3": (-23.64, 10.41, 180),
    "D2": (-32.05, 7.68, 180),
    "D1": (-23.6, 12.78, 0),
    "R1": (-36.35, 7.75, 0),
    "R2": (-34.9, 8.27, 90),
    "C4": (-35.51, 13.22, 180),
    "C2": (-11.9, 1.0, 90),
    "C5": (-20.2, -2.61, 180),
    "C6": (-20.25, -1.03, 180),
    "C7": (-31.3, -7.06, 180),
    "C9": (-23.22, -11.13, 180),
    "C10": (-34.5, -7.7, 180),
    "C11": (-20.2, -4.16, 180),
    "C12": (-23.22, -12.68, 180),
}


TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[^\s()"]+|[()]')


def parse(text):
    """Read KiCad S-expressions, retaining quoted atoms for lossless writing."""
    stack = [[]]
    for token in TOKEN.findall(text):
        if token == "(":
            child = []
            stack[-1].append(child)
            stack.append(child)
        elif token == ")":
            stack.pop()
        else:
            stack[-1].append(token)
    assert len(stack) == len(stack[0]) == 1, "Invalid KiCad expression"
    return stack[0][0]


def fields(block, name):
    return (item for item in block if isinstance(item, list) and item[0] == name)


def field(block, name, default=None):
    return next(fields(block, name), default)


def atom(token):
    return json.loads(token) if token.startswith('"') else token


def quote(text):
    return json.dumps(text, ensure_ascii=False)


def render(block):
    return "(" + " ".join(render(item) if isinstance(item, list) else item for item in block) + ")"


def read_netlist():
    export = parse((HERE / "ara.net").read_text())
    parts, nets = {}, {}
    for comp in fields(field(export, "components"), "comp"):
        ref = atom(field(comp, "ref")[1])
        assert ref not in parts, f"Duplicate component {ref}"
        footprint = field(comp, "footprint", [None, '""'])[1]
        assert atom(footprint), f"{ref}: no footprint assigned"
        sheet = atom(field(field(comp, "sheetpath"), "tstamps")[1])
        stamp = atom(field(comp, "tstamps")[1])
        custom = {}
        for entry in fields(field(comp, "fields"), "field"):
            key = atom(field(entry, "name")[1])
            if key not in {"Footprint", "Datasheet", "Description"}:
                custom[key] = atom(entry[2]) if len(entry) > 2 else ""
        properties = {atom(field(entry, "name")[1]) for entry in fields(comp, "property")}
        parts[ref] = (atom(footprint), atom(field(comp, "value")[1]), sheet.rstrip("/") + "/" + stamp, custom, properties)
        nets[ref] = {}
    for net in fields(field(export, "nets"), "net"):
        name = atom(field(net, "name")[1])
        for node in fields(net, "node"):
            ref, pin = (atom(field(node, tag)[1]) for tag in ("ref", "pin"))
            assert ref in nets and pin not in nets[ref], (ref, pin, name)
            nets[ref][pin] = name
    return parts, nets


def library_path(footprint):
    lib, name = footprint.split(":")
    roots = {atom(field(entry, "name")[1]): atom(field(entry, "uri")[1])
             for entry in fields(parse((HERE / "fp-lib-table").read_text()), "lib")}
    root = Path(roots[lib].replace("${KIPRJMOD}", str(HERE))) if lib in roots else LIB / f"{lib}.pretty"
    return root / f"{name}.kicad_mod"


def uid(tag):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "ara-floorplan/" + tag))


def rot(x, y, deg):
    """KiCad footprint rotation: positive = counter-clockwise on screen (Y down)."""
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def courtyard_boxes(fp, x, y, deg):
    """Return a conservative courtyard box."""
    graphics = [item for item in fp if isinstance(item, list)
                and item[0] in {"fp_rect", "fp_line", "fp_poly"}
                and field(item, "layer") == ["layer", '"F.CrtYd"']]
    points = set()
    for item in graphics:
        coords = field(item, "pts")[1:] if item[0] == "fp_poly" else [
            field(item, "start"), field(item, "end")]
        points.update(tuple(map(float, xy[1:])) for xy in coords)

    def bounds(vertices):
        xy = [rot(px, py, deg) for px, py in vertices]
        return (round(x + min(a for a, _ in xy), 6), round(y + min(b for _, b in xy), 6),
                round(x + max(a for a, _ in xy), 6), round(y + max(b for _, b in xy), 6))

    assert points, f"Missing courtyard for {fp[1]}"
    return [bounds(points)]


def embed(ref, footprint, x, y, deg, value, path, custom, properties, nets):
    """Library footprint -> board footprint. Pad/text angles are absolute in a board."""
    source = library_path(footprint)
    if not source.is_file():
        raise FileNotFoundError(f"{ref}: unknown footprint {footprint} ({source})")
    raw = source.read_text()
    side = "B" if ref in SWD_PADS else "F"
    # The SWD footprints are symmetric single pads, without paste.
    fp = parse(raw.replace('"F.', '"B.') if side == "B" else raw)
    assert field(fp, "layer") == ["layer", quote(side + ".Cu")], (ref, footprint)
    boxes = courtyard_boxes(parse(raw), x, y, deg)
    fp[1] = quote(footprint)
    output = [f'(footprint {fp[1]}', f'(layer "{side}.Cu") (uuid "{uid(ref)}")',
              f'(at {OX + x:.4f} {OY + y:.4f} {deg}) (path {quote(path)})']
    for key, val in custom.items():
        output.append(f'(property {quote(key)} {quote(val)} (at 0 0 {deg}) (layer "F.Fab")'
                      ' (hide yes) (effects (font (size 1 1) (thickness 0.15))))')
    assigned = {}
    for item in fp[2:]:
        kind = item[0]
        if kind in {"version", "generator", "generator_version", "layer"}:
            continue
        if kind == "attr":
            # Board BOM/DNP attributes follow the symbol, independent of library defaults.
            inherited = {"exclude_from_bom", "dnp"}
            item = [attr for attr in item if attr not in inherited] + sorted(inherited & properties)
        if kind in {"pad", "property", "fp_text"}:
            at = field(item, "at")
            angle = (float(at[3]) if len(at) > 3 else 0) + deg
            at[3:] = [f"{angle % 360:g}"]
        if side == "B" and kind in {"property", "fp_text"}:
            field(item, "effects").append(["justify", "mirror"])
        if kind == "property" and atom(item[1]) in {"Reference", "Value"}:
            item[2] = quote(ref if atom(item[1]) == "Reference" else value)
            field(item, "layer")[1] = quote(side + ".Fab")
        if kind == "zone":
            # Board footprint zones store absolute vertices, unlike pads and graphics.
            for polygon in fields(item, "polygon"):
                for point in fields(field(polygon, "pts"), "xy"):
                    dx, dy = rot(*map(float, point[1:]), deg)
                    point[1:] = [f"{OX + x + dx:.4f}", f"{OY + y + dy:.4f}"]
        if kind == "pad":
            pin = atom(item[1])
            assert field(item, "net") is None, (ref, pin)
            if pin:
                item.append(["net", quote(nets[pin])])
                assigned[pin] = atom(field(item, "net")[1])
        stamp = field(item, "uuid")
        if stamp:
            stamp[1] = quote(uid(ref + atom(stamp[1])))
        output.append(render(item))
    assert assigned == nets, (ref, assigned, nets)
    return "\n\t".join(output) + "\n)", boxes


def P(x, y):
    return f"(xy {OX + x:.4f} {OY + y:.4f})"


def edge(tag, pts):
    return "\n".join(
        f'\t(gr_line (start {OX + a[0]:.4f} {OY + a[1]:.4f}) (end {OX + b[0]:.4f} {OY + b[1]:.4f})'
        f' (stroke (width 0.1) (type default)) (layer "Edge.Cuts") (uuid "{uid(f"{tag}{i}")}"))'
        for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])))


def rect_pts(r):
    return [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]


def hole(i, x, y, r):
    return (f'\t(gr_circle (center {OX + x:.4f} {OY + y:.4f}) (end {OX + x + r:.4f} {OY + y:.4f})'
            f' (stroke (width 0.1) (type default)) (fill no) (layer "Edge.Cuts") (uuid "{uid(f"post{i}")}"))')


def point_box_distance(box, x, y):
    x0, y0, x1, y1 = box
    return math.hypot(max(x0 - x, x - x1, 0), max(y0 - y, y - y1, 0))


def boss_guide(i, x, y):
    return (f'\t(gr_circle (center {OX + x:.4f} {OY + y:.4f}) (end {OX + x + BOSS_R:.4f} {OY + y:.4f})'
            f' (stroke (width 0.1) (type dash)) (fill no) (layer "Dwgs.User") (uuid "{uid(f"boss{i}")}"))')


def note_rect(tag, r, label):
    x0, y0, x1, y1 = r
    return (f'\t(gr_rect (start {OX + x0:.4f} {OY + y0:.4f}) (end {OX + x1:.4f} {OY + y1:.4f})'
            f' (stroke (width 0.1) (type dash)) (fill no) (layer "Dwgs.User") (uuid "{uid(tag)}"))\n'
            f'\t(gr_text "{label}" (at {OX + (x0 + x1) / 2:.4f} {OY + (y0 + y1) / 2:.4f} 0) (layer "Dwgs.User")'
            f' (uuid "{uid(tag + "t")}") (effects (font (size 1 1) (thickness 0.12))))')


def swd_labels():
    for ref, label in zip(sorted(SWD_PADS), ("DIO", "CLK", "RST", "3V3", "GND")):
        x, y, _ = PARTS[ref]
        yield (f'(gr_text "{label}" (at {OX + x:.4f} {OY + y + 1.9:.4f} 0)'
               f' (layer "B.SilkS") (uuid "{uid(ref + "/label")}")'
               ' (effects (font (size 0.8 0.8) (thickness 0.12)) (justify mirror)))')


def keepout(tag, r, footprints_only=False, allow_module=False):
    x0, y0, x1, y1 = r
    rule = "allowed" if footprints_only else "not_allowed"
    footprints = "allowed" if allow_module else "not_allowed"
    layers = '"F.Cu"' if footprints_only else '"F.Cu" "In1.Cu" "In2.Cu" "B.Cu"'
    return f'''\t(zone (net 0) (net_name "") (layers {layers}) (uuid "{uid(tag)}") (name "{tag}")
\t\t(hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no)
\t\t(keepout (tracks {rule}) (vias {rule}) (pads {rule}) (copperpour {rule}) (footprints {footprints}))
\t\t(fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
\t\t(polygon (pts {P(x0, y0)} {P(x1, y0)} {P(x1, y1)} {P(x0, y1)}))
\t)'''


HEADER = '''(kicad_pcb
\t(version 20260206)
\t(generator "ara_gen_floorplan")
\t(generator_version "10.0")
\t(general (thickness 1.0) (legacy_teardrops no))
\t(paper "A4")
\t(title_block (title "ARA rev 2.1 - 79.95 x 29.3") (comment 1 "F.Cu: components and routing, faces the back of the device")
\t\t(comment 2 "In1.Cu: GND plane / In2.Cu: power and routing / B.Cu: routing")
\t\t(comment 3 "JLCPCB 1.0 mm JLC7628: limits in ara.kicad_pro and ara.kicad_dru"))
\t(layers
\t\t(0 "F.Cu" signal) (4 "In1.Cu" power) (6 "In2.Cu" mixed) (2 "B.Cu" signal)
\t\t(9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive")
\t\t(13 "F.Paste" user) (15 "B.Paste" user)
\t\t(5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen")
\t\t(1 "F.Mask" user) (3 "B.Mask" user)
\t\t(17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments")
\t\t(21 "Eco1.User" user "User.Eco1") (23 "Eco2.User" user "User.Eco2")
\t\t(25 "Edge.Cuts" user) (27 "Margin" user)
\t\t(31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard")
\t\t(35 "F.Fab" user) (33 "B.Fab" user)
\t)
\t(setup (pad_to_mask_clearance 0) (solder_mask_min_width 0.1) (allow_soldermask_bridges_in_footprints no)
        (stackup
            (layer "F.SilkS" (type "Top Silk Screen"))
            (layer "F.Paste" (type "Top Solder Paste"))
            (layer "F.Mask" (type "Top Solder Mask") (thickness 0.0127) (epsilon_r 3.8))
            (layer "F.Cu" (type "copper") (thickness 0.035))
            (layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.6))
            (layer "In1.Cu" (type "copper") (thickness 0.0152))
            (layer "dielectric 2" (type "core") (thickness 0.4) (material "FR4") (epsilon_r 4.6))
            (layer "In2.Cu" (type "copper") (thickness 0.0152))
            (layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "7628") (epsilon_r 4.6))
            (layer "B.Cu" (type "copper") (thickness 0.035))
            (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.0127) (epsilon_r 3.8))
            (layer "B.Paste" (type "Bottom Solder Paste"))
            (layer "B.SilkS" (type "Bottom Silk Screen"))
        )
    )
\t(net 0 "")'''


def main():
    outline = rect_pts((PCB_X0, -PCB_HW, PCB_X1, PCB_HW))
    antenna = (ANT_X0, -PCB_HW, PCB_X1, PCB_HW)
    batt_zone = BATT

    parts, nets = read_netlist()
    if PARTS.keys() != parts.keys():
        raise ValueError(f"Missing placements: {sorted(parts.keys() - PARTS.keys())}."
                         f" Unknown placements: {sorted(PARTS.keys() - parts.keys())}.")
    blocks, boxes = [], {}
    for ref, (footprint, value, path, custom, properties) in parts.items():
        text, boxes[ref] = embed(ref, footprint, *PARTS[ref], value, path, custom, properties, nets[ref])
        blocks.append(text)

    body = [HEADER, *blocks, edge("edge", outline), edge("slot", rect_pts(SLOT)),
            *(hole(i, x, y, POST_R) for i, (x, y) in enumerate(POSTS)),
            *(boss_guide(i, x, y) for i, (x, y) in enumerate(POSTS)),
            *swd_labels(),
            note_rect("batt", BATT, "BATTERY 30x20x7 (0.3 under board)"),
            note_rect("tail", TAIL, "FPC TAIL (under board)"),
            note_rect("plug", PLUG, "JST PLUG"),
            note_rect("spk", SPK, "SPEAKER 14x20 (case floor)"),
            note_rect("disp", DISP, "DISPLAY outline (other side)"),
            keepout("ANTENNA_NO_COPPER", antenna, allow_module=True),
            keepout("BATTERY_NO_PARTS", batt_zone, True),
            keepout("FPC_TAIL_NO_PARTS", TAIL, True),
            keepout("JST_PLUG_NO_PARTS", PLUG, True),
            ")"]
    # All rectangles are in case coordinates. Post holes use their actual circular outline.
    def inside(r, x, y):
        return r[0] <= x <= r[2] and r[1] <= y <= r[3]

    def overlaps(a, b):
        return (min(a[2], b[2]) - max(a[0], b[0]) > 1e-6 and
                min(a[3], b[3]) - max(a[1], b[1]) > 1e-6)

    fixed_areas = {"FPC slot": SLOT, "battery": batt_zone, "FPC tail": TAIL,
                   "JST plug": PLUG, "antenna": antenna}
    blocked = [r for rectangles in boxes.values() for r in rectangles] + list(fixed_areas.values())
    refs = list(boxes)
    for i, ref in enumerate(refs):
        obstacles = [(other, q) for other in refs[i + 1:] for q in boxes[other]
                     if (ref in SWD_PADS) == (other in SWD_PADS)]
        obstacles.extend((name, area) for name, area in fixed_areas.items()
                         if not (ref == "U1" and name == "antenna"))
        for r in boxes[ref]:
            for other, q in obstacles:
                assert not overlaps(r, q), f"Courtyard overlap: {ref} {r} vs {other} {q}"
            if ref not in {"J1", "U1", "SW1", "SW2", "SW3", "SW4"}:
                assert PCB_X0 <= r[0] and r[2] <= PCB_X1, (ref, r)
                # These courtyard margins extend beyond the bodies at the ledge.
                body_half_y = {"C4": 0.475, "D1": 0.9, "L1": 2.1}.get(ref)
                max_y = abs(PARTS[ref][1]) + body_half_y if body_half_y else max(-r[1], r[3])
                assert max_y <= LEDGE_Y, (ref, r)
    # Heights in case README Stack/Layout and the package envelopes in SCHEMATIC.md.
    # The JST body, unlike its solder/assembly courtyard, stops short of the speaker.
    j2_x, j2_y, j2_angle = PARTS["J2"]
    assert j2_angle == 180
    j2_body = (j2_x - 3.95, j2_y - 4.4, j2_x + 3.95, j2_y + 3.2)
    l1_x, l1_y, l1_angle = PARTS["L1"]
    assert l1_angle == 0
    l1_body = (l1_x - 2.1, l1_y - 2.1, l1_x + 2.1, l1_y + 2.1)
    bodies = {"J2": [j2_body], "L1": [l1_body]}
    height = {"U6": 1.4, "J1": 3.16, "J2": 5.5, "J3": 2.0, "L1": 3.0, "U1": 2.29,
              **dict.fromkeys(("SW1", "SW2", "SW3", "SW4"), 3.3)}
    pcm = (BATT[0] - BATT_PCM, BATT[1], BATT[0], BATT[3])
    for ref, rectangles in boxes.items():
        # Capacitors, resistors and test pads are below the boss height limit.
        # Treat other packages as tall unless their height is listed explicitly.
        h = height.get(ref, BOSS_HEIGHT_LIMIT if ref.startswith(("C", "R", "TP")) else 2.0)
        x, y, _ = PARTS[ref]
        # These courtyards include workspace beyond the pads at a post hole.
        # KiCad DRC checks the full copper-to-edge clearance.
        pad_half_size = {"TP1": (0.75, 0.75), "TP2": (0.75, 0.75), "C4": (1.225, 0.475)}
        hole_boxes = rectangles
        if ref in pad_half_size:
            dx, dy = pad_half_size[ref]
            hole_boxes = [(x - dx, y - dy, x + dx, y + dy)]
        for px, py in POSTS:
            for r in hole_boxes:
                assert point_box_distance(r, px, py) >= POST_R, f"{ref} overlaps post hole at {(px, py)}"
        for r in bodies.get(ref, rectangles):
            if ref not in SWD_PADS and h > BOSS_HEIGHT_LIMIT:
                for px, py in POSTS:
                    assert point_box_distance(r, px, py) >= BOSS_R, f"{ref} overlaps insert boss at {(px, py)}"
            assert not overlaps(r, SPK) or h <= 3.7, f"{ref} exceeds 4.1 mm speaker gap minus 0.4 mm"
            assert not overlaps(r, pcm) or h <= 3.3, f"{ref} exceeds lead-end clearance"
            assert h <= 7.3, f"{ref} exceeds floor clearance"

    OUT.write_text("\n".join(body) + "\n")
    # Estimate free placement area on a 0.1 mm raster.
    free = free_tall = 0
    for ix in range(math.ceil((PCB_X1 - PCB_X0) * 10)):
        for iy in range(round(PCB_HW * 20)):
            x, y = PCB_X0 + (ix + 0.5) / 10, -PCB_HW + (iy + 0.5) / 10
            if (x >= PCB_X1 or abs(y) > LEDGE_Y or any(inside(r, x, y) for r in blocked)
                    or any(math.hypot(x - px, y - py) < POST_R for px, py in POSTS)):
                continue
            free += 1
            free_tall += (not inside(SPK, x, y)
                          and all(math.hypot(x - px, y - py) >= BOSS_R for px, py in POSTS))
    board = ((PCB_X1 - PCB_X0) * 2 * PCB_HW
             - (SLOT[2] - SLOT[0]) * (SLOT[3] - SLOT[1]) - len(POSTS) * math.pi * POST_R**2)
    for ref, rectangles in boxes.items():
        for r in rectangles:
            print(f"{ref:4s} courtyard CAD x {r[0]:7.2f}..{r[2]:7.2f}  y {r[1]:7.2f}..{r[3]:7.2f}")
    print(f"board area            {board:8.1f} mm2")
    print(f"free placement area   {free / 100:8.1f} mm2 (of which {free_tall / 100:.1f} mm2 outside the speaker and boss envelopes)")
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
