#!/usr/bin/env python3
"""Export the checked rev 2.1 board for a top-side JLCPCB assembly order."""
import csv
import re
import subprocess
from collections import defaultdict

from gen_floorplan import HERE, OUT, atom, field, fields, parse, read_netlist

DEST = HERE.parent / "jlcpcb"


def write_csv(name, header, rows):
    with (DEST / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def ref_order(ref):
    prefix, number = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups()
    return prefix, int(number)


def main():
    parts, _ = read_netlist()
    board = parse(OUT.read_text())
    footprints = {next(atom(p[2]) for p in fields(fp, "property") if p[1] == '"Reference"'): fp
                  for fp in fields(board, "footprint")}
    if footprints.keys() != parts.keys():
        raise ValueError("Board and schematic reference lists differ")

    bom = defaultdict(list)
    cpl = []
    for ref, (footprint, value, _, custom, properties) in sorted(parts.items(), key=lambda p: ref_order(p[0])):
        if ref.startswith("TP"):
            continue
        placement = footprints[ref]
        assert field(placement, "layer") == ["layer", '"F.Cu"'], ref
        code = custom.get("LCSC", "")
        if "dnp" in properties:
            bom[(value + " — DNP for JLCPCB, hand-fit", footprint.split(":")[1], "")].append(ref)
            continue
        if not code:
            raise ValueError(f"{ref} has no assembly part code")
        bom[(value, footprint.split(":")[1], code)].append(ref)
        x, y, *rotation = map(float, field(placement, "at")[1:])
        angle = rotation[0] if rotation else 0
        cpl.append((ref, f"{x:.4f}mm", f"{-y:.4f}mm", "Top", f"{angle % 360:g}"))

    fab = DEST / "gerbers"
    fab.mkdir(parents=True, exist_ok=True)
    write_csv("BOM.csv", ("Comment", "Designator", "Footprint", "LCSC Part #"),
              ((value, ",".join(refs), footprint, code) for (value, footprint, code), refs in bom.items()))
    write_csv("CPL.csv", ("Designator", "Mid X", "Mid Y", "Layer", "Rotation"), cpl)

    layers = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts"
    settings = [
        ["gerbers", "--check-zones", "--subtract-soldermask", "--layers", layers],
        ["drill", "--excellon-separate-th", "--excellon-oval-format", "route"],
    ]
    for options in settings:
        subprocess.run(["kicad-cli", "pcb", "export", *options,
                        "--output", str(fab) + "/", OUT.name], cwd=HERE, check=True)
    print(f"{len(cpl)} CPL placements, {sum(map(len, bom.values()))} populated parts including hand-fit")


if __name__ == "__main__":
    main()
