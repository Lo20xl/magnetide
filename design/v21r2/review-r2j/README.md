# Magnetide v21-r2j

Nominal CAD for design review. This revision corrects the demonstrated r2i fit faults and provides a reproducible check of the exported assembly. It is a candidate for a fabricator and teacher to review before any cutting or powered testing.

## Open the model

- `Magnetide-v21r2j-review.step` is the full assembly in millimetres. `yoke-top-review.step` and `yoke-bottom-review.step` contain the same folded steel geometry as the corresponding assembly components.
- `review-stl/` contains two different trays, a common cap (quantity two), an inlet and a rear outlet. The meshes retain their assembly coordinates.
- `assembled-review.png` and `exploded-review.png` show the exported STEP. Teal parts are unwired solid placeholders that reserve room for later insulated terminals.
- `verified_geometry.json` records the read-back geometry checks. Use Python with build123d 0.13.0 and its OpenCascade bindings to regenerate and check the files. The optional image renderer additionally uses NumPy, Pillow and the Windows Georgia and Segoe UI fonts.

```text
python build_review.py
python verify_review.py
python preview_review.py
```

## Nominal geometry

| Feature | Candidate geometry |
| --- | --- |
| Envelope | 150 × 81 × 45 mm |
| Main passage | 40 × 14 mm, with the tray at X = 18–142 mm and a straight outlet from X = 142–147 mm |
| Inlet | 48 × 30 mm mouth, taper over X = 0–18 mm |
| Magnets | 96 modeled 20 × 10 × 5 mm tiles, 120 mm active span and 17 mm nominal face gap |
| Magnet pocket | 120.8 × 40.7 mm in plan, 0.25 mm nominal relief above the tile stack under the lid |
| Graphite pair | 124 × 16 × 2 mm each; 14 mm exposed height along the tray |
| Polymer interfaces | Yoke corners relieved, four Ø2.5 × 1.4 mm inward pegs at each end, Ø2.9 × 1.8 mm blind seats |
| Yoke | 3 mm thickness, wall bends R3 internal / R6 external, lug bends R1.5 internal / R4.5 external |
| Insulated terminal envelope | Two lateral sites at X = 132 mm, Z = +4.3 mm with Ø5 mm steel openings and Ø2.5 mm polymer pilot ports |

Nominal pole orientation uses south on the upper face toward the bore and north on the lower face toward the bore. X increases from inlet to outlet and Z points up. With the positive plate at negative Y and the negative plate at positive Y, conventional current points along +Y, the gap field along +Z, and the modeled force along +X. The CAD labels follow that convention. The actual poles and field still require a physical check.

## Read-back results

The reimported STEP has 108 valid solids, including 96 magnet tiles and two terminal placeholders. Bounding-box screening covered all 5,778 pairs. OpenCascade evaluated 226 exact common volumes and found zero positive overlaps above 0.00005 mm³. The central 147 × 39.9998 × 13.9998 mm gauge intersects zero material. All eight end pegs enter their seats. The old straight bypass behind the graphite is blocked at the outlet, and the old axial drill location is solid. The terminal placeholders meet their respective plates and have 0.30 mm minimum separation from the yoke. This distance describes the nominal solids and carries no electrical rating. All five STL files have one closed, consistently wound mesh each.

## Fabrication and physical validation

The folder contains folded STEP files for review. Derive the eventual flat pattern from an agreed material and the fabricator's measured bend allowance, springback, brake access and lug-root relief. Confirm the two side openings, hardware access and fastener tightening with the fabricator. For comparison, ideal R3/R1.5 arcs give a volume-preserving geometric model at a neutral factor of 0.5. At the old assumed K = 0.44, the calculated illustration is 91.57 mm between non-lug edges, 112.43 mm between lug tips, and hole rows at ±52.465 mm from the blank center, before tool-, relief-, or process-specific changes. Those are estimates for geometric review.

Confirm print shrinkage, peg fit, adhesive clearance and magnet tile dimensions before ordering production parts. The side openings reserve room for electrode connections. Select and verify the actual terminal, insulation, lead strain relief and wet seal. The exterior shell-to-insert seams still need the intended wet/dry boundary, sealing details and unpowered validation. Include corrosion control and confirm the effect of any coating or seam treatment on fit and field. Measure dry mass, magnetic field and hydraulic behavior on the physical prototype. Keep water and electrical tests separate until the leak and insulation checks are complete and the supervising teacher approves the powered procedure.
