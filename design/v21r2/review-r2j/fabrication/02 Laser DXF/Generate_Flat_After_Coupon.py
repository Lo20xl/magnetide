"""Generate the nominal Magnetide r2j laser profiles. Requires ezdxf.

Distances in mm. Enter two shop-confirmed K-factors after coupon checks.
If thickness, radius or folded geometry changes, review the STEP and this
pattern together before producing a replacement cutting file.
"""

import argparse
from dataclasses import dataclass
from math import pi
from pathlib import Path

import ezdxf
from ezdxf import units


LENGTH = 150.0
THICKNESS = 3.0
HALF_CROWN = 22.5
WALL_STRAIGHT = 16.5
WALL_TO_LUG = 12.0
LUG_STRAIGHT = 10.5
LUG_HOLE_FROM_TANGENT = 6.75
RELIEF_RADIUS = 1.5
LUG_INTERVALS = ((28.0, 52.0), (98.0, 122.0))
HOLE_X = (33.5, 46.5, 103.5, 116.5)
HOLE_RADIUS = 1.7
R_WALL = 3.0
R_LUG = 1.5


@dataclass(frozen=True)
class Flat:
    k_wall: float = .44
    k_lug: float = .44

    @property
    def wall_ba(self):
        return pi / 2 * (R_WALL + self.k_wall * THICKNESS)

    @property
    def lug_ba(self):
        return pi / 2 * (R_LUG + self.k_lug * THICKNESS)

    @property
    def wall_bend(self):
        return HALF_CROWN + self.wall_ba / 2

    @property
    def lug_start(self):
        return HALF_CROWN + self.wall_ba + WALL_TO_LUG

    @property
    def lug_bend(self):
        return self.lug_start + self.lug_ba / 2

    @property
    def wall_edge(self):
        return HALF_CROWN + self.wall_ba + WALL_STRAIGHT

    @property
    def lug_edge(self):
        return self.lug_start + self.lug_ba + LUG_STRAIGHT

    @property
    def hole_y(self):
        return self.lug_start + self.lug_ba + LUG_HOLE_FROM_TANGENT

    @property
    def terminal_y(self):
        return self.wall_edge - 4.3

    def outline(self):
        top = [(0.0, self.wall_edge, 0.0)]
        r = RELIEF_RADIUS
        for left, right in LUG_INTERVALS:
            top.extend([
                (left - 2 * r, self.wall_edge, 0.0),
                (left - 2 * r, self.lug_start, 1.0),
                (left, self.lug_start, 0.0),
                (left, self.lug_edge, 0.0),
                (right, self.lug_edge, 0.0),
                (right, self.lug_start, 1.0),
                (right + 2 * r, self.lug_start, 0.0),
                (right + 2 * r, self.wall_edge, 0.0),
            ])
        top.append((LENGTH, self.wall_edge, 0.0))
        previous = [0.0] + [p[2] for p in top[:-1]]
        bottom = [(x, -y, bulge) for (x, y, _), bulge in zip(top, previous)]
        return top + bottom[::-1]


def make_document():
    doc = ezdxf.new("R2000")
    doc.units = units.MM
    doc.header["$MEASUREMENT"] = 1
    doc.layers.new("CUT", dxfattribs={"color": 7})
    return doc


def make_yoke(flat, output, reference=False):
    doc = make_document()
    space = doc.modelspace()
    space.add_lwpolyline(flat.outline(), format="xyb", close=True, dxfattribs={"layer": "CUT"})
    for sign in (-1, 1):
        for x in HOLE_X:
            space.add_circle((x, sign * flat.hole_y), HOLE_RADIUS, dxfattribs={"layer": "CUT"})
    if reference:
        for name, color in (("BEND_WALL", 5), ("BEND_LUG", 1), ("REF_TERMINAL", 6)):
            doc.layers.new(name, dxfattribs={"color": color})
        for sign in (-1, 1):
            y = sign * flat.wall_bend
            space.add_line((0, y), (LENGTH, y), dxfattribs={"layer": "BEND_WALL"})
            y = sign * flat.lug_bend
            for left, right in LUG_INTERVALS:
                space.add_line((left, y), (right, y), dxfattribs={"layer": "BEND_LUG"})
            space.add_circle((132, sign * flat.terminal_y), 2.5,
                             dxfattribs={"layer": "REF_TERMINAL"})
    doc.saveas(output)


def make_coupon(output, width):
    doc = make_document()
    vertices = [(0, 0), (25, 0), (25, width), (0, width)]
    doc.modelspace().add_lwpolyline(vertices, close=True, dxfattribs={"layer": "CUT"})
    doc.saveas(output)


def generate(output, flat):
    output.mkdir(parents=True, exist_ok=True)
    make_yoke(flat, output / "L01_Yoke_Blank_CUT_ONLY_Qty2.dxf")
    make_yoke(flat, output / "L01_Yoke_Bend_Reference_DO_NOT_CUT.dxf", reference=True)
    make_coupon(output / "L02_Wall_Bend_Coupon_CUT_ONLY_Qty1.dxf", flat.wall_edge)
    make_coupon(output / "L03_Lug_Bend_Coupon_CUT_ONLY_Qty1.dxf",
                WALL_TO_LUG + flat.lug_ba + LUG_STRAIGHT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--k-wall", type=float, default=.44)
    parser.add_argument("--k-lug", type=float, default=.44)
    args = parser.parse_args()
    if not all(0.0 <= k <= 0.5 for k in (args.k_wall, args.k_lug)):
        parser.error("K-factors must lie between 0 and 0.50 for this flat-pattern method")
    generate(args.output, Flat(args.k_wall, args.k_lug))
