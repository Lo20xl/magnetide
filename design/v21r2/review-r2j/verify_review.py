"""Read back the STEP output and record nominal geometry checks."""

from itertools import combinations
import json
import math
from pathlib import Path
import struct
import sys
from collections import defaultdict

import build123d as cad
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps


TOL = 5e-5
ROOT = Path(__file__).parent
DEFAULT = ROOT / "Magnetide-v21r2j-review.step"


def box(at, size):
    return cad.Solid.make_box(*size, cad.Plane(origin=at))


def boolean_volume(operation, left, right):
    result = operation(left.wrapped, right.wrapped)
    if not result.IsDone():
        raise RuntimeError(f"Boolean failed on {left.label!r} and {right.label!r}")
    properties = GProp_GProps()
    BRepGProp.VolumeProperties_s(result.Shape(), properties)
    return abs(properties.Mass())


def common(left, right):
    return boolean_volume(BRepAlgoAPI_Common, left, right)


def interval_overlap(left, right):
    return all(min(high) - max(low) > TOL for high, low in zip(
        zip(left.max, right.max), zip(left.min, right.min)
    ))


def distances(size):
    return [round(float(value), 4) for value in size]


def mesh_counts(path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + 50 * count:
        raise ValueError(f"Malformed binary STL {path.name}")
    edges = defaultdict(list)
    for index in range(count):
        coords = struct.unpack_from("<12fH", data, 84 + 50 * index)[3:12]
        abc = [tuple(round(coord, 5) for coord in coords[n:n+3]) for n in (0, 3, 6)]
        for a, b in zip(abc, abc[1:] + abc[:1]):
            edges[tuple(sorted((a, b)))].append((index, a < b))
    neighbors = defaultdict(set)
    for group in edges.values():
        if len(group) == 2:
            a, b = (entry[0] for entry in group)
            neighbors[a].add(b)
            neighbors[b].add(a)
    faces = {0}
    frontier = [0]
    while frontier:
        for face in neighbors[frontier.pop()] - faces:
            faces.add(face)
            frontier.append(face)
    return {"facets": count, "first_component": len(faces),
            "bad_edges": sum(len(g) != 2 or g[0][1] == g[1][1]
                             for g in edges.values())}


def verify(path):
    assembly = cad.import_step(path)
    parts = {part.label: part for part in assembly.children}
    bounds = {name: part.bounding_box() for name, part in parts.items()}
    pairs = list(combinations(parts, 2))
    candidates = [pair for pair in pairs if interval_overlap(*(bounds[key] for key in pair))]
    volumes = {f"{a} | {b}": common(parts[a], parts[b]) for a, b in candidates}
    overlaps = {key: round(value, 6) for key, value in volumes.items() if value > TOL}
    steel = parts["Steel_Top"]
    radii = sorted({round(f.radius, 3) for f in steel.faces() if f.radius is not None})
    radii_targets = all(r in radii for r in (1.5, 3.0, 4.5, 6.0))
    lug_bend = any(
        f.radius is not None and abs(f.radius - 1.5) < TOL
        and 27.0 < abs(f.center().Y) < 31.0 for f in steel.faces()
    )
    magnets = [p for n, p in parts.items() if n.startswith("Tile_")]
    bottom = [m for m in magnets if m.bounding_box().max.Z < 0]
    top = [m for m in magnets if m.bounding_box().min.Z > 0]
    lengths = [distances(parts[f"Electrode_{flag}"].bounding_box().size) for flag in ("P", "N")]
    pole_gap = round(min((p.bounding_box().min.Z for p in top), default=0.0)
                     - max((p.bounding_box().max.Z for p in bottom), default=0.0), 4)
    active_span = round(max((p.bounding_box().max.X for p in top), default=0.0)
                        - min((p.bounding_box().min.X for p in top), default=0.0), 4)
    center_bore = common(assembly, box((0, -19.9999, -6.9999), (147, 39.9998, 13.9998)))
    back_access = common(assembly, box((18.001, 22.03, .02), (131.9, .09, .05)))
    beam = box((141.6, -.2, 13.3), (5.3, .4, .4))
    old_drill_blocking_volume = common(assembly, beam)
    pegs = {}
    for name, x in (("Bellmouth", 18.05), ("Rear_Block", 140.8)):
        for sign_y in (-1, 1):
            for sign_z in (-1, 1):
                gauge = box((x, sign_y * 23.4 - .2, sign_z * 12.75 - .25), (1.0, .4, .5))
                pegs[f"{name} Y{sign_y:+d} Z{sign_z:+d}"] = round(common(parts[name], gauge), 6)
    terminal_clearance = {}
    terminal_contacts = {}
    for flag in ("P", "N"):
        plug = parts.get(f"Insulation_Envelope_{flag}")
        if plug is None:
            continue
        terminal_clearance[flag] = round(min(plug.distance_to(parts[f"Steel_{side}"])
                                             for side in ("Top", "Bottom")), 6)
        terminal_contacts[flag] = round(plug.distance_to(parts[f"Electrode_{flag}"]), 6)
    meshes = {stl.name: mesh_counts(stl) for stl in sorted((path.parent / "review-stl").glob("*.stl"))}
    xfers = {}
    for side in ("top", "bottom"):
        extracted = path.parent / f"yoke-{side}-review.step"
        if extracted.exists():
            separate = cad.import_step(extracted)
            embedded = parts[f"Steel_{side.title()}"]
            xfers[side] = sum(boolean_volume(BRepAlgoAPI_Cut, a, b) for a, b in [
                (separate, embedded), (embedded, separate)
            ])
    checks = {
        "all_shapes_valid": assembly.is_valid and all(p.is_valid for p in parts.values()),
        "envelope_150_x_81_x_45": distances(assembly.bounding_box().size) == [150, 81, 45],
        "every_pair_has_zero_positive_overlap": not overlaps,
        "clear_central_40_x_14_bore": center_bore < TOL,
        "nominal_magnet_span_120_mm": active_span == 120.0,
        "nominal_magnet_face_gap_17_mm": pole_gap == 17.0,
        "96_dimensioned_tiles": len(top) == 48 and len(bottom) == 48
        and all(distances(tile.bounding_box().size) == [20,10,5] for tile in magnets),
        "two_124_x_16_x_2_graphite_plates": lengths == [[124,2,16],[124,2,16]],
        "actual_inside_and_outside_bend_radii": radii_targets and lug_bend,
        "all_eight_end_pegs_reach_tray": all(math.isclose(v, .2, abs_tol=TOL) for v in pegs.values()),
        "old_open_outlet_route_behind_electrode_is_blocked": back_access > .015,
        "old_drill_line_solid_through_rear": math.isclose(old_drill_blocking_volume, 5.3 * .4 * .4,
                                                            abs_tol=TOL),
        "five_closed_stl_components": len(meshes) == 5 and all(
            n["bad_edges"] == 0 and n["facets"] == n["first_component"] for n in meshes.values()
        ),
        "separate_yokes_match_assembly": len(xfers) == 2 and all(v < TOL for v in xfers.values()),
        "upward_field_would_drive_plus_x_with_labeled_electrodes": (
            bounds["Electrode_P"].max.Y < 0 < bounds["Electrode_N"].min.Y
        ),
        "terminal_envelopes_reach_their_respective_graphite_plates": (
            len(terminal_contacts) == 2 and all(v <= TOL for v in terminal_contacts.values())
        ),
        "terminal_envelopes_clear_steel": (
            len(terminal_clearance) == 2 and min(terminal_clearance.values()) >= .299
        ),
    }
    return {
        "assembly": path.name, "material_overlap_threshold_mm3": TOL,
        "solids": len(assembly.solids()), "possible_pairs": len(pairs),
        "exact_common_tests_after_bbox_screen": len(candidates),
        "positive_overlaps_mm3": overlaps, "bore_gauge_common_mm3": round(center_bore,6),
        "steel_cylinder_radii_mm": radii, "slot_geometry_electrodes_X_Y_Z_mm": lengths,
        "magnet_active_span_mm": active_span, "magnet_face_gap_mm": pole_gap,
        "nominal_peg_probe_common_mm3": pegs,
        "removed_bypass_gauge_common_mm3": round(back_access,6),
        "rear_drill_axis_common_mm3": round(old_drill_blocking_volume,6),
        "separate_steel_difference_mm3": xfers, "mesh_topology": meshes,
        "terminal_envelope_clearance_to_steel_mm": terminal_clearance,
        "terminal_envelope_clearance_to_matched_electrode_mm": terminal_contacts,
        "steel_volumes_mm3": {side: round(parts[f"Steel_{side}"].volume, 6)
                               for side in ("Top", "Bottom")},
        "checks": checks
    }


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    report = verify(path)
    output = json.dumps(report, indent=2)
    if path.resolve() == DEFAULT.resolve():
        (ROOT / "verified_geometry.json").write_text(output + "\n", encoding="utf-8")
    print(output)
    sys.exit(not all(report["checks"].values()))
