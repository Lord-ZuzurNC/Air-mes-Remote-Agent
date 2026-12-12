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
    # J1's contacts interleave D+, D-, D+, D-. Join the contacts on opposite
    # sides of the row and reserve a coupled In2 trunk to the U1 device pins.
    # The trunk's 0.30 mm centre spacing opens up around the via launches.
    plus, minus = "/USB_D+", "/USB_D-"
    plus_j1, plus_u1 = (81.5, 90.9971), (118.8, 92.5)
    minus_j1, minus_u1 = (82.0, 92.4), (120.07, 93.0)
    return [
        protected_wire("F.Cu", width, plus, [(80.5, 91.455), (80.5, 91.0014),
                       (80.8347, 90.6667), (81.1696, 90.6667), plus_j1, (81.5, 91.455)]),
        protected_wire("F.Cu", width, minus, [(81.0, 91.455), (81.0, 91.9216),
                       (81.3757, 92.2973), (81.6099, 92.2973), (82.0, 91.9072), (82.0, 91.455)]),
        protected_wire("F.Cu", width, minus, [(82.0, 91.9072), minus_j1]),
        protected_wire("In2.Cu", width, plus, [plus_j1, (81.5, 91.55), (81.9, 91.95),
                       (82.95, 91.95), (83.5, 92.5), plus_u1]),
        protected_wire("In2.Cu", width, minus, [minus_j1, (82.6, 93.0), (82.8, 93.0), (83.0, 92.8),
                       (117.8, 92.8), (118.0, 93.0), minus_u1]),
        protected_wire("F.Cu", width, plus, [plus_u1, (118.8, 91.25)]),
        protected_wire("F.Cu", width, minus, [minus_u1, (120.07, 91.25)]),
        *(protected_via(plus, p) for p in (plus_j1, plus_u1)),
        *(protected_via(minus, p) for p in (minus_j1, minus_u1)),
    ]


def local_critical_wiring(width):
    # Short RTC branches between Y1, the load capacitors, and the U1 RTC pins.
    # Place the module-side vias beyond the land pattern.
    plus, minus = "/XTAL_32K_P", "/XTAL_32K_N"
    plus_y1, plus_u1 = (120.35, 88.95), (126.42, 92.30)
    minus_y1, minus_u1 = (119.15, 89.0), (125.15, 92.30)
    boost = "/EPD_SW"
    switch_junction = (68.1325, 111.42)
    return [
        protected_wire("F.Cu", width, plus, [(120.92, 87.95), (120.92, 88.38),
                       plus_y1, (120.35, 89.74)]),
        protected_wire("F.Cu", width, minus, [(118.42, 87.95), (118.42, 88.27),
                       minus_y1, (119.38, 89.23), (119.38, 89.74)]),
        protected_wire("In2.Cu", width, plus, [plus_y1, (120.35, 89.45), (121.35, 90.45),
                       (124.57, 90.45), plus_u1]),
        protected_wire("In2.Cu", width, minus, [minus_y1, (119.15, 89.70), (120.25, 90.80),
                       (123.65, 90.80), minus_u1]),
        protected_wire("F.Cu", width, plus, [plus_u1, (126.42, 91.25)]),
        protected_wire("F.Cu", width, minus, [minus_u1, (125.15, 91.25)]),
        *(protected_via(plus, p) for p in (plus_y1, plus_u1)),
        *(protected_via(minus, p) for p in (minus_y1, minus_u1)),
        # Keep the entire switch node on F.Cu with no layer transitions.
        protected_wire("F.Cu", 0.26, boost, [(66.27, 111.42), switch_junction,
                       (68.1325, 110.43), (69.5325, 109.03), (71.18, 109.03),
                       (72.21, 110.06), (72.21, 110.41)]),
        protected_wire("F.Cu", 0.26, boost, [switch_junction, (68.1325, 112.2375),
                       (68.275, 112.38)]),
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

    def add_zones(parent, origin=(0, 0), angle=0):
        for zone in fields(parent, "zone"):
            keepout = field(zone, "keepout")
            if not keepout or field(keepout, "tracks") != ["tracks", "not_allowed"]:
                continue
            zone_layers = field(zone, "layers", field(zone, "layer"))
            points = []
            for xy in field(field(zone, "polygon"), "pts")[1:]:
                offset = rotate(tuple(map(float, xy[1:])), -angle)
                points.append(tuple(a + b for a, b in zip(origin, offset)))
            (zx0, zy0), (zx1, zy1) = bounds(points)
            if zx0 >= x1 or zy0 >= y1 or zx1 <= x0 or zy1 <= y0:
                continue
            for layer in LAYERS:
                if quote(layer) in zone_layers:
                    obstructions.append(f"(keepout {polygon(layer, points)})")

    add_zones(board)
    placement, library = [], []
    wiring = usb_wiring(width) + local_critical_wiring(width)
    stacks, nets = {}, defaultdict(list)
    for footprint in fields(board, "footprint"):
        reference = next(atom(p[2]) for p in fields(footprint, "property") if p[1] == '"Reference"')
        x, y, *rotation = map(float, field(footprint, "at")[1:])
        angle = rotation[0] if rotation else 0
        add_zones(footprint, (x, y), angle)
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
                # Reserve both translator data escapes before fanout takes
                # the narrow strip between the left edge and the FPC slot.
                escape_x = {'"4"': 59.97, '"9"': 57.28}.get(pad[1])
                if reference == "U7" and escape_x is not None:
                    start = (px + x, py + y)
                    end = (escape_x, start[1])
                    wiring.extend([
                        protected_wire("F.Cu", width, net_name, [start, end]),
                        protected_via(net_name, end),
                    ])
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
