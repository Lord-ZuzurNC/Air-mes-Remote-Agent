#!/usr/bin/env python3
"""Route the ARA floorplan through Specctra DSN/SES using Freerouting."""
import argparse
from collections import defaultdict
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from gen_floorplan import atom, field, fields, parse, quote

HERE = Path(__file__).resolve().parent
BOARD = HERE / "ara.kicad_pcb"
LAYERS = ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu")
JAVA = "/usr/lib/jvm/java-25-openjdk-amd64/bin/java"
JAR = Path.home() / ".local/share/freerouting/freerouting-2.6.0.jar"
VIA = "ARA_through_450_200"
VIA_DIAMETER, VIA_DRILL = 0.45, 0.20
SIGNAL_WIDTH = 0.16
POWER_WIDTHS = {"+3V3": 0.35, "VBAT": 0.35, "VBUS": 0.22, "+1V8": 0.20}


def rotate(point, degrees):
    angle = math.radians(degrees)
    x, y = point
    return (x * math.cos(angle) - y * math.sin(angle),
            x * math.sin(angle) + y * math.cos(angle))


def coords(points):
    return " ".join(f"{round(x * 1000, 3):g} {round(-y * 1000, 3):g}" for x, y in points)


def circle(center, radius, count=48):
    return [tuple(a + b for a, b in zip(center, rotate((radius, 0), i * 360 / count)))
            for i in range(count)]


def polygon(layer, points):
    return f"(polygon {layer} 0 {coords([*points, points[0]])})"


def rect_points(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def pad_shapes(pad, layers, angle):
    width, height = map(float, field(pad, "size")[1:])
    kind = pad[3]
    if kind == "circle":
        return [f"(circle {layer} {width * 1000:g})" for layer in layers]
    if kind == "custom":
        # MK1's ground annulus surrounds the acoustic NPTH. The hole obstacle
        # removes its centre for routing while the pin remains on the anchor.
        primitive = field(field(pad, "primitives"), "gr_circle")
        center = tuple(map(float, field(primitive, "center")[1:]))
        end = tuple(map(float, field(primitive, "end")[1:]))
        radius = math.dist(center, end) + float(field(primitive, "width")[1]) / 2
        # The padstack must contain its origin, including the anchor.
        return [f"(circle {layer} {2 * radius * 1000:g} {coords([rotate(center, -angle)])})"
                for layer in layers]
    if kind == "rect":
        points = rect_points(-width / 2, -height / 2, width / 2, height / 2)
    elif kind in ("oval", "roundrect"):
        ratio = float(field(pad, "roundrect_rratio", [None, "0.5"])[1])
        radius = min(width, height) * ratio
        points = []
        for corner, (x, y) in enumerate(rect_points(
                radius - width / 2, radius - height / 2,
                width / 2 - radius, height / 2 - radius)):
            for step in range(7):
                dx, dy = rotate((radius, 0), 180 + corner * 90 + step * 15)
                points.append((x + dx, y + dy))
    else:
        raise ValueError(f"Unsupported copper pad shape {kind}")
    unique = dict.fromkeys(tuple(round(v, 6) for v in rotate(p, -angle)) for p in points)
    return [polygon(layer, list(unique)) for layer in layers]


def outline(board):
    edges = [item for item in board[1:] if isinstance(item, list)
             and field(item, "layer") == ["layer", '"Edge.Cuts"']]
    lines = []
    holes = []
    for edge in edges:
        if edge[0] == "gr_line":
            lines.append([tuple(map(float, field(edge, key)[1:])) for key in ("start", "end")])
        elif edge[0] == "gr_circle":
            center = tuple(map(float, field(edge, "center")[1:]))
            end = tuple(map(float, field(edge, "end")[1:]))
            holes.append((center, math.dist(center, end)))
        else:
            raise ValueError(f"Unsupported Edge.Cuts primitive {edge[0]}")
    loops = []
    while lines:
        loop = lines.pop(0)
        while loop[-1] != loop[0]:
            for i, (start, end) in enumerate(lines):
                if loop[-1] in (start, end):
                    loop.append(end if loop[-1] == start else start)
                    lines.pop(i)
                    break
            else:
                raise ValueError("Open Edge.Cuts loop")
        loops.append(loop[:-1])
    return sorted(loops, key=lambda loop: math.dist(*bounds(loop)), reverse=True), holes


def bounds(points):
    x, y = zip(*points)
    return (min(x), min(y)), (max(x), max(y))


def protected_wire(layer, width, net, points):
    return (f"(wire (path {layer} {width * 1000:g} {coords(points)}) "
            f"(net {quote(net)}) (type protect))")


def protected_via(net, point):
    return f"(via {VIA} {coords([point])} (net {quote(net)}) (type protect))"


def usb_wiring(width):
    # Join the interleaved J1 contacts on opposite sides of the contact row.
    # The long run uses one layer and a common ground plane, with matched
    # launches to the two 27-ohm termination resistors next to the module.
    plus, minus = "/USB_CONN_D+", "/USB_CONN_D-"
    plus_j1, minus_j1 = (81.5, 90.9971), (82.0, 92.4)
    plus_u1, minus_u1 = (124.0, 108.85), (122.88, 108.22)
    return [
        protected_wire("F.Cu", width, plus, [(80.5, 91.455), (80.5, 91.0014),
                       (80.8347, 90.6667), (81.1696, 90.6667), plus_j1, (81.5, 91.455)]),
        protected_wire("F.Cu", width, minus, [(81.0, 91.455), (81.0, 91.9216),
                       (81.3757, 92.2973), (81.6099, 92.2973), (82.0, 91.9072), (82.0, 91.455)]),
        protected_wire("F.Cu", width, minus, [(82.0, 91.9072), minus_j1]),
        protected_wire("In2.Cu", width, plus, [plus_j1, (81.5, 92.72), (83.5, 94.72), (84.2, 95.02), (97.05, 107.87), (97.33, 108.15),
                       (115.0, 108.15), (115.7, 108.85), plus_u1]),
        protected_wire("In2.Cu", width, minus, [minus_j1, (97.45, 107.85), (115.15, 107.85),
                       (115.52, 108.22), minus_u1]),
        protected_wire("F.Cu", width, plus, [plus_u1, (124.0, 107.48)]),
        protected_wire("F.Cu", width, minus, [minus_u1, (122.88, 107.48)]),
        protected_wire("F.Cu", width, "/USB_D+", [(123.7, 104.65), (123.7, 106.22), (124.0, 106.52)]),
        protected_wire("F.Cu", width, "/USB_D-", [(122.9, 104.65), (122.9, 106.50), (122.88, 106.52)]),
        *(protected_via(plus, p) for p in (plus_j1, plus_u1)),
        *(protected_via(minus, p) for p in (minus_j1, minus_u1)),
    ]


def mic_wiring(width):
    # Reserve the short via launches in the narrow rail beside the panel slot.
    wake = "/MIC_WAKE_1V8"
    mic_wake, translator_wake = (59.38, 98.82), (57.30, 104.05)
    escapes = (
        ("/MIC_DATA", (57.77, 95.44), (57.30, 95.44)),
        ("/MIC_WAKE", (59.5, 104.05), (59.97, 104.05)),
        (wake, (59.65, 99.26), mic_wake),
        (wake, (57.80, 104.05), translator_wake),
        ("/MIC_THSEL_1V8", (57.6, 99.26), (57.6, 98.79)),
        ("/MIC_THSEL_1V8", (57.8, 104.45), (57.31, 104.66)),
        ("/GND", (57.37, 108.87), (57.37, 108.41)),
        ("/GND", (57.37, 110.82), (57.37, 111.14)),
    )
    wiring = [item for net, start, end in escapes
              for item in (protected_wire("F.Cu", width, net, [start, end]), protected_via(net, end))]
    wiring.append(protected_wire("B.Cu", width, wake, [mic_wake, (58.78, 99.42),
                                 (57.85, 99.42), (57.85, 103.50), translator_wake]))
    # Preserve the THSEL and PDM clock launches on the narrow side of the slot.
    thsel = (59.7699, 104.7214)
    clk_u7, clk_mic = (59.614, 94.896), (58.4429, 101.252)
    wiring.extend([
        protected_wire("F.Cu", width, "/MIC_THSEL", [(59.5, 104.45), (59.5, 104.4515), thsel]),
        protected_wire("In2.Cu", width, "/MIC_THSEL", [thsel, (60.067, 105.0185),
                       (60.067, 107.3604), (60.258, 107.5514), (61.3, 107.5514)]),
        protected_via("/MIC_THSEL", thsel),
        protected_wire("F.Cu", width, "/MIC_CLK_1V8", [(59.47, 95.04), clk_u7]),
        protected_wire("F.Cu", width, "/MIC_CLK_1V8", [(57.7875, 101.252), clk_mic]),
        protected_wire("B.Cu", width, "/MIC_CLK_1V8", [clk_u7, (59.8464, 95.1284),
                       (59.8464, 99.8485), clk_mic]),
        protected_via("/MIC_CLK_1V8", clk_u7),
        protected_via("/MIC_CLK_1V8", clk_mic),
    ])
    # C30's supply escape stays between the post hole and the board edge.
    c30_supply, u8_supply = (57.37, 109.83), (59.2274, 105.2843)
    wiring.extend([
        protected_wire("F.Cu", 0.35, "/+3V3", [(58.85, 104.7), (58.85, 104.9069), u8_supply]),
        protected_wire("In2.Cu", 0.20, "/+3V3", [c30_supply, (57.37, 109.68),
                       (57.93, 109.12), (57.93, 105.90), (58.245, 105.585),
                       (58.9267, 105.585), u8_supply]),
        protected_via("/+3V3", c30_supply),
        protected_via("/+3V3", u8_supply),
    ])
    return wiring


def crystal_wiring(width):
    plus, minus = "/XTAL_32K_P", "/XTAL_32K_N"
    return [
        protected_wire("F.Cu", width, plus, [(117.45, 95.83), (118.22, 95.83),
                       (118.30, 95.75), (119.55, 95.75), (120.85, 95.75), (121.9, 96.8)]),
        protected_wire("F.Cu", width, minus, [(117.45, 98.17), (118.17, 98.17),
                       (118.25, 98.25), (119.55, 98.25), (121.25, 98.25), (121.9, 97.6)]),
    ]


def local_critical_wiring():
    boost = "/EPD_SW"
    switch_junction = (69.1525, 111.51)
    return [
        # Keep the boost input capacitor and inductor on the same copper layer.
        protected_wire("F.Cu", 0.35, "/+3V3", [(62.765, 113.22), (62.97, 113.22), (64.68, 111.51)]),
        # Keep the entire switch node on F.Cu with no layer transitions.
        protected_wire("F.Cu", 0.26, boost, [(67.38, 111.51), switch_junction,
                       (69.1525, 110.43), (70.5525, 109.03), (71.18, 109.03),
                       (72.21, 110.06), (72.21, 110.41)]),
        protected_wire("F.Cu", 0.26, boost, [switch_junction, (69.1525, 112.2475),
                       (69.285, 112.38)]),
    ]


def write_dsn(board, output, rules, reserve_ground_layer):
    custom = "\n".join(line for line in BOARD.with_suffix(".kicad_dru").read_text().splitlines()
                       if not line.lstrip().startswith("#"))
    custom_rules = {atom(r[1]): r for r in fields(parse(f"({custom})"), "rule")}
    track_rule = custom_rules["JLCPCB pad to track spacing"]
    clearance = max(rules["min_clearance"],
                    float(field(track_rule, "constraint")[2][1].removesuffix("mm"))) + 0.005
    width = max(rules["min_track_width"], SIGNAL_WIDTH)
    edge_margin = rules["min_copper_edge_clearance"] + 0.005
    loops, holes = outline(board)
    (x0, y0), (x1, y1) = bounds(loops[0])
    # Freerouting's outline gives no KiCad copper-edge allowance.
    # A thin obstacle band keeps its exact outline as well as that allowance.
    edge_extra = edge_margin - clearance
    obstructions = []
    for a, b in zip(loops[0], loops[0][1:] + loops[0][:1]):
        obstructions.append(f"(keepout (path signal {edge_extra * 2000:g} {coords([a, b])}))")
    for slot in loops[1:]:
        (sx0, sy0), (sx1, sy1) = bounds(slot)
        if set(slot) != set(rect_points(sx0, sy0, sx1, sy1)):
            raise ValueError("Expected a rectangular Edge.Cuts slot")
        points = rect_points(sx0 - edge_extra, sy0 - edge_extra,
                             sx1 + edge_extra, sy1 + edge_extra)
        obstructions.append(f"(keepout {polygon('signal', points)})")
    for center, radius in holes:
        obstructions.append(f"(keepout (circle signal {(radius + edge_extra) * 2000:g} "
                            f"{coords([center])}))")

    def add_zones(parent):
        # Both board and embedded footprint zones use absolute coordinates.
        for zone in fields(parent, "zone"):
            keepout = field(zone, "keepout")
            if not keepout or field(keepout, "tracks") != ["tracks", "not_allowed"]:
                continue
            zone_layers = field(zone, "layers", field(zone, "layer"))
            points = [tuple(map(float, xy[1:]))
                      for xy in field(field(zone, "polygon"), "pts")[1:]]
            (zx0, zy0), (zx1, zy1) = bounds(points)
            if zx0 >= x1 or zy0 >= y1 or zx1 <= x0 or zy1 <= y0:
                continue
            for layer in LAYERS:
                if quote(layer) in zone_layers:
                    obstructions.append(f"(keepout {polygon(layer, points)})")

    add_zones(board)
    placement, library = [], []
    wiring = usb_wiring(width) + crystal_wiring(width) + mic_wiring(width) + local_critical_wiring()
    stacks, nets = {}, defaultdict(list)
    for footprint in fields(board, "footprint"):
        reference = next(atom(p[2]) for p in fields(footprint, "property") if p[1] == '"Reference"')
        x, y, *rotation = map(float, field(footprint, "at")[1:])
        angle = rotation[0] if rotation else 0
        add_zones(footprint)
        image = f"image_{reference}"
        placement.append(f"(component {image} (place {reference} {coords([(x, y)])} front 0))")
        pins = []
        for index, pad in enumerate(fields(footprint, "pad"), 1):
            layer_tokens = field(pad, "layers")[1:]
            layers = [layer for layer in LAYERS if quote(layer) in layer_tokens or '"*.Cu"' in layer_tokens]
            if not layers:
                continue
            px, py, *pad_rotation = map(float, field(pad, "at")[1:])
            px, py = rotate((px, py), -angle)
            if pad[2] == "np_thru_hole":
                drill = float(field(pad, "drill")[1])
                radius = drill / 2 + rules["min_hole_clearance"] - clearance + 0.005
                obstructions.append(f"(keepout (circle signal {radius * 2000:g} "
                                    f"{coords([(px + x, py + y)])}))")
                continue
            shapes = tuple(pad_shapes(pad, layers, pad_rotation[0] if pad_rotation else 0))
            stack = stacks.setdefault(shapes, f"pad_{len(stacks)}")
            pins.append(f"(pin {stack} {index} {coords([(px, py)])})")
            net = field(pad, "net")
            if net:
                net_name = atom(net[-1])
                nets[net_name].append(f"{reference}-{index}")
        library.append(f"(image {image} {' '.join(pins)})")

    for shapes, name in stacks.items():
        library.append(f"(padstack {name} " + " ".join(f"(shape {shape})" for shape in shapes) + ")")
    library.append(f"(padstack {VIA} " + " ".join(
        f"(shape (circle {layer} {VIA_DIAMETER * 1000:g}))" for layer in LAYERS) + " (attach off))")
    network = [f"(net {quote(net)} (pins {' '.join(pins)}))" for net, pins in nets.items()]
    for idx, (net, track_width) in enumerate(POWER_WIDTHS.items()):
        network.append(f'(class Power{idx} {quote("/" + net)} (rule (width {track_width * 1000:g})))')
    layer_settings = []
    for index, layer in enumerate(LAYERS):
        active = "off" if reserve_ground_layer and layer == "In1.Cu" else "on"
        direction = "horizontal" if index % 2 == 0 else "vertical"
        layer_settings.append(f"(layer_rule {layer} (active {active}) "
                              f"(preferred_direction {direction}) "
                              "(preferred_direction_trace_costs 1.0) "
                              "(against_preferred_direction_trace_costs 1.5))")
    sections = [
        '(parser (string_quote ") (space_in_quoted_tokens on) (host_cad "KiCad"))',
        "(resolution um 1000) (unit um)",
        "(structure " + " ".join(f"(layer {layer} (type signal))" for layer in LAYERS),
        "(boundary (path pcb 0 " + coords([*loops[0], loops[0][0]]) + "))",
        *obstructions,
        "(autoroute_settings " + " ".join(layer_settings) + ")",
        f"(via {VIA}) (rule (width {width * 1000:g}) (clearance {clearance * 1000:g})) )",
        "(placement " + "\n".join(placement) + ")",
        "(library " + "\n".join(library) + ")",
        "(network " + "\n".join(network) + ")",
        "(wiring " + "\n".join(wiring) + ")",
    ]
    output.write_text("(pcb ARA\n" + "\n".join(sections) + "\n)\n")


def import_ses(session, minimum_width):
    routes = field(parse(session.read_text()), "routes")
    unit, scale = field(routes, "resolution")[1:]
    if unit != "um":
        raise ValueError(f"Unexpected SES unit {unit}")
    factor = 1000 * int(scale)
    segments, vias = [], []

    def point(x, y):
        return f"{int(x) / factor:.6f} {-int(y) / factor:.6f}"

    for net in fields(field(routes, "network_out"), "net"):
        name = quote(atom(net[1]))
        for wire in fields(net, "wire"):
            _, layer, width, *positions = field(wire, "path")
            if atom(layer) not in LAYERS or len(positions) % 2:
                raise ValueError(f"Invalid SES path {wire}")
            # Freerouting can neck down below the board's minimum width.
            # Restore the floor before checking clearances in KiCad.
            track_width = max(minimum_width, int(width) / factor)
            points = [point(x, y) for x, y in zip(positions[::2], positions[1::2])]
            for start, end in zip(points, points[1:]):
                if start != end:
                    segments.append(f'(segment (start {start}) (end {end}) '
                                    f'(width {track_width:.6f}) '
                                    f'(layer {quote(atom(layer))}) (net {name}))')
        for via in fields(net, "via"):
            _, stack, x, y, *_ = via
            if atom(stack) != VIA:
                raise ValueError(f"Unexpected via padstack {stack}")
            vias.append(f'(via (at {point(x, y)}) (size {VIA_DIAMETER}) (drill {VIA_DRILL}) '
                        f'(layers "F.Cu" "B.Cu") (net {name}))')
    if not segments:
        raise ValueError("Freerouting returned no routed tracks")
    return segments, vias


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--passes", type=int, default=30)
    parser.add_argument("--all-layers", action="store_true", help="Allow traces on In1.Cu")
    args = parser.parse_args()
    source = BOARD.read_text()
    board = parse(source)
    if any(field(board, tag) for tag in ("segment", "via", "arc")):
        parser.error("Run gen_floorplan.py first to regenerate the placed board.")
    project = json.loads(BOARD.with_suffix(".kicad_pro").read_text())
    rules = project["board"]["design_settings"]["rules"]
    loops, _ = outline(board)
    (x0, y0), (x1, y1) = bounds(loops[0])
    with TemporaryDirectory(prefix=".ara-route-", dir=HERE) as directory:
        work = Path(directory)
        dsn, ses = work / "ara.dsn", work / "ara.ses"
        write_dsn(board, dsn, rules, not args.all_layers)
        env = os.environ | {key: directory for key in ("XDG_CONFIG_HOME", "XDG_DATA_HOME",
                                                      "XDG_CACHE_HOME", "XDG_STATE_HOME")}
        subprocess.run([JAVA, "-jar", str(JAR), "--gui.enabled=false", "-de", str(dsn),
                        "-do", str(ses), "--router.autorouter.max_passes=" + str(args.passes)], cwd=work, env=env, check=True)
        segments, vias = import_ses(ses, rules["min_track_width"])
        xy = " ".join(f"(xy {x} {y})" for x, y in rect_points(x0, y0, x1, y1))
        zone = ('(zone (net "/GND") (layer "In1.Cu") (name "ARA ground plane") '
                '(hatch edge 0.5) (connect_pads yes (clearance 0.15)) (min_thickness 0.15) '
                '(fill yes (thermal_gap 0.25) (thermal_bridge_width 0.25)) '
                f'(polygon (pts {xy})))')
        output = work / BOARD.name
        output.write_text(source.rstrip()[:-1] + "\n".join(
            "\t" + item for item in [*segments, *vias, zone]) + "\n)\n")
        output.replace(BOARD)
    print(f"Imported {len(segments)} segments and {len(vias)} vias")


if __name__ == "__main__":
    main()
