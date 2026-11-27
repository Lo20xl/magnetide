"""Magnetide r2j nominal CAD review candidate derived from the r2i build123d model.

Writes only to this script's folder. Units are millimetres. The feedthrough
mounts contain solid placeholders for a future qualified insulated connection.
"""

from pathlib import Path

from build123d import (
    Align, Box, Color, Compound, Plane, Polygon, Pos, Rectangle, Solid,
    export_step, export_stl, extrude, loft, mirror,
)


ROOT = Path(__file__).parent
L, W, T = 150.0, 57.0, 3.0
Z_OUT, Z_IN = 22.5, 19.5
R_WALL, R_LUG = 3.0, 1.5
TAB_X, TAB_L, TAB_OUT = (40.0, 110.0), 24.0, 40.5
BORE_Y, BORE_Z = 20.0, 7.0
OUTSIDE_Y = 25.35
TRAY_START, TRAY_END, END = 18.0, 142.0, 147.0
MAGNET_START, MAGNET_END = 20.0, 140.0
MAGNET_Z_LOW, MAGNET_Z_HIGH = 8.5, 18.5
POCKET_X_CLEARANCE, POCKET_Y_CLEARANCE = 0.4, 0.35
ELECTRODE_Y_BACK, ELECTRODE_Z = 22.0, 8.0
PEG_R, PEG_HOLE_R = 1.25, 1.45
PEG_LENGTH, PEG_HOLE_DEPTH = 1.4, 1.8
PEG_Y, PEG_Z = 23.4, 12.75
FEED_X, FEED_Z = 132.0, 4.3
MIN = (Align.MIN, Align.MIN, Align.MIN)


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=MIN)


def cylinder(radius, length, origin, direction):
    return Solid.make_cylinder(radius, length, Plane(origin=origin, z_dir=direction))


def quarter_ring(x0, x1, cy, cz, ri, window):
    direction = (1, 0, 0)
    outer = cylinder(ri + T, x1 - x0, (x0, cy, cz), direction)
    inner = cylinder(ri, x1 - x0, (x0, cy, cz), direction)
    return (outer - inner) & box(x0, x1, *window)


def yoke():
    wall_top = Z_IN - R_WALL
    y_top = W / 2 - (R_WALL + T)
    y_lug = W / 2 + R_LUG
    z_lug = T + R_LUG
    corner = quarter_ring(0, L, y_top, wall_top, R_WALL,
                          (y_top, y_top + T + R_WALL, wall_top, Z_OUT))
    side = corner + box(0, L, W / 2 - T, W / 2, z_lug, wall_top)
    tab_intervals = [(x - TAB_L / 2, x + TAB_L / 2) for x in TAB_X]
    wall_intervals = [(0, tab_intervals[0][0]),
                      (tab_intervals[0][1], tab_intervals[1][0]),
                      (tab_intervals[1][1], L)]
    for start, stop in wall_intervals:
        side += box(start, stop, W / 2 - T, W / 2, 0, z_lug)
    for x, (start, stop) in zip(TAB_X, tab_intervals):
        side += quarter_ring(start, stop, y_lug, z_lug, R_LUG,
                             (W / 2 - T, y_lug, 0, z_lug))
        side += box(start, stop, y_lug, TAB_OUT, 0, T)
        for delta in (-6.5, 6.5):
            side -= cylinder(1.7, 5, (x + delta, 36.75, -1), (0, 0, 1))
    full = box(0, L, -y_top, y_top, Z_IN, Z_OUT) + side + mirror(side, about=Plane.XZ)
    bottom = mirror(full, about=Plane.XY)
    # The reserved terminal holes are on the upper half only.
    for sign in (-1, 1):
        full -= cylinder(2.5, 6, (FEED_X, sign * 24.5, FEED_Z), (0, sign, 0))
    return full, bottom


def chamfer_tool():
    section = Plane.YZ * Polygon(
        (22.15, 19.5), (25.35,16.3), (30,16.3), (30,25), (22.15,25), align=None
    )
    return extrude(section, amount=L, dir=(1, 0, 0))


def outside_corners(shape):
    tool = chamfer_tool()
    return (
        shape - tool - mirror(tool, about=Plane.XZ)
        - mirror(tool, about=Plane.XY)
        - mirror(mirror(tool, about=Plane.XY), about=Plane.XZ)
    )


def pegs(face, sign, radius, depth, top_only=False):
    solids = []
    for side in (-1, 1):
        for level in ((1,) if top_only else (-1, 1)):
            solids.append(cylinder(radius, depth, (face, side * PEG_Y, level * PEG_Z),
                                   (sign, 0, 0)))
    return solids


def trays():
    x0, x1 = TRAY_START, TRAY_END
    tray = box(x0, x1, -OUTSIDE_Y, OUTSIDE_Y, BORE_Z, Z_IN)
    tray -= box(MAGNET_START - POCKET_X_CLEARANCE, MAGNET_END + POCKET_X_CLEARANCE,
                -BORE_Y - POCKET_Y_CLEARANCE, BORE_Y + POCKET_Y_CLEARANCE,
                MAGNET_Z_LOW, Z_IN + 1.0)
    tray -= box(x0 + 1, x1 - 1, -21.5, 21.5, MAGNET_Z_HIGH, Z_IN + 1.0)
    for side in (-1, 1):
        y0, y1 = sorted((side * BORE_Y, side * (ELECTRODE_Y_BACK + .2)))
        tray -= box(x0, x1, y0, y1, BORE_Z, ELECTRODE_Z)
        y0, y1 = sorted((side * (ELECTRODE_Y_BACK + .2), side * 24.2))
        tray += box(x0, x1, y0, y1, 0, BORE_Z)
    for face, direction in ((x0, 1), (x1, -1)):
        for cavity in pegs(face, direction, PEG_HOLE_R, PEG_HOLE_DEPTH, top_only=True):
            tray -= cavity
    tray = outside_corners(tray)
    upper = tray
    lower = mirror(tray, about=Plane.XY)
    for side in (-1, 1):
        upper -= cylinder(1.25, 3.5, (FEED_X, side * ELECTRODE_Y_BACK, FEED_Z),
                          (0, side, 0))
    return upper, lower


def cap_pair():
    lid = box(19.15, 140.85, -21.35, 21.35, MAGNET_Z_HIGH, Z_IN)
    lid -= box(MAGNET_START - POCKET_X_CLEARANCE, MAGNET_END + POCKET_X_CLEARANCE,
               -BORE_Y - POCKET_Y_CLEARANCE, BORE_Y + POCKET_Y_CLEARANCE,
               MAGNET_Z_HIGH - 0.1, MAGNET_Z_HIGH + 0.25)
    return lid, mirror(lid, about=Plane.XY)


def ends():
    section_count = 28
    sections = []
    for i in range(section_count + 1):
        u = i / section_count
        width = 2 * (BORE_Y + (24.0 - BORE_Y) * (1 - u) ** 2)
        height = 2 * (BORE_Z + (15.0 - BORE_Z) * (1 - u) ** 2)
        sections.append(Plane.YZ.offset(TRAY_START * u) * Rectangle(width, height))
    front = box(0, TRAY_START, -OUTSIDE_Y, OUTSIDE_Y, -Z_IN, Z_IN) - loft(sections)
    rear = (box(TRAY_END, END, -OUTSIDE_Y, OUTSIDE_Y, -Z_IN, Z_IN)
            - box(TRAY_END, END, -BORE_Y, BORE_Y, -BORE_Z, BORE_Z))
    for peg in pegs(TRAY_START, 1, PEG_R, PEG_LENGTH):
        front += peg
    for peg in pegs(TRAY_END, -1, PEG_R, PEG_LENGTH):
        rear += peg
    return outside_corners(front), outside_corners(rear)


def review_terminal(side):
    # A solid, unwired placeholder demonstrates a polymer/steel isolation
    # envelope. Final conductor, strain relief, potting and seal are open work.
    origin = (FEED_X, side * ELECTRODE_Y_BACK, FEED_Z)
    inner = cylinder(1.15, 3.65, origin, (0, side, 0))
    outer = cylinder(2.2, 3.5, (FEED_X, side * 25.65, FEED_Z), (0, side, 0))
    return inner + outer


def magnet_tiles():
    for station in range(6):
        x = MAGNET_START + 20 * station
        for lane in range(4):
            y = -20 + 10 * lane
            for layer in range(2):
                z = MAGNET_Z_LOW + 5 * layer
                top = box(x, x + 20, y, y + 10, z, z + 5)
                bottom = mirror(top, about=Plane.XY)
                yield f"Tile_T_{station + 1}_{lane + 1}_{layer + 1}", top, "#db6255"
                yield f"Tile_B_{station + 1}_{lane + 1}_{layer + 1}", bottom, "#5688ba"


def main():
    steel_top, steel_bottom = yoke()
    tray_top, tray_bottom = trays()
    cap_top, cap_bottom = cap_pair()
    bellmouth, rear = ends()
    electrode_on_positive_y = box(TRAY_START, TRAY_END, BORE_Y, ELECTRODE_Y_BACK,
                                  -ELECTRODE_Z, ELECTRODE_Z)
    parts = [
        ("Steel_Top", steel_top, "#bbc5ce"), ("Steel_Bottom", steel_bottom, "#bbc5ce"),
        ("Tray_Top", tray_top, "#e8a34d"), ("Tray_Bottom", tray_bottom, "#e8a34d"),
        ("Cap_Top", cap_top, "#eac579"), ("Cap_Bottom", cap_bottom, "#eac579"),
        ("Electrode_P", mirror(electrode_on_positive_y, about=Plane.XZ), "#464f58"),
        ("Electrode_N", electrode_on_positive_y, "#464f58"),
        ("Bellmouth", bellmouth, "#e8a34d"), ("Rear_Block", rear, "#e8a34d"),
        ("Insulation_Envelope_P", review_terminal(-1), "#26a9a5"),
        ("Insulation_Envelope_N", review_terminal(1), "#26a9a5"),
        *magnet_tiles(),
    ]
    for name, shape, color in parts:
        assert len(shape.solids()) == 1 and shape.is_valid, f"Invalid part {name}"
        shape.label = name
        shape.color = Color(color)
    assembly = Compound(children=[part[1] for part in parts], label="Magnetide-v21r2j-review")
    export_step(assembly, ROOT / "Magnetide-v21r2j-review.step")
    for side, shape in (("top", steel_top), ("bottom", steel_bottom)):
        single = Solid(shape.solids()[0].wrapped)
        single.label = f"Steel_{side.title()}"
        export_step(single, ROOT / f"yoke-{side}-review.step")
    meshes = ROOT / "review-stl"
    meshes.mkdir(exist_ok=True)
    for name, solid in (("tray-upper", tray_top), ("tray-lower", tray_bottom),
                        ("cap", cap_top), ("bellmouth", bellmouth), ("rear-block", rear)):
        export_stl(solid, meshes / f"{name}.stl", tolerance=.025, angular_tolerance=.10)


if __name__ == "__main__":
    main()
