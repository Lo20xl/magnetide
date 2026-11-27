# Magnetide v21-r2i archive

This folder records the earlier r2i design. Use the [r2j engineering review
candidate](../review-r2j/) for current geometry and read-back checks.

The shipped r2i STEP had eight interfering solid pairs. The folded yoke and
DXF differ in volume by about 11%. The rear retention features fail to engage
the trays, and the proposed axial lead route misses the graphite contacts.
Do not use the archived flat pattern, drill instructions, or build guide
for fabrication.

The 483 mT field is a model input and the boat speeds cited in the old guide
are from published work. [Evidence and limits](../../../docs/VALIDATION.md)
gives the provenance.

---

## What's in this folder

| Path | What it is |
|---|---|
| `Magnetide-v21r2i-assembly.step` | Full assembly, 18 solids, mm units. Opens in Fusion/SolidWorks/FreeCAD. |
| `yoke-steel-top.step` | Archived upper folded steel model. |
| `yoke-steel-bottom.step` | Same part, mirrored. |
| `docs/Build-Instructions.pdf` | Picture-by-picture build manual — 7 numbered steps, one render each, pre-power checklist. |
| `docs/Design-Document.pdf` | Part list, sizes, tolerances, magnetic/electrical design, revision history. |
| `docs/archive/` | Earlier text-style assembly instructions (superseded). |
| `print/*.stl` | Four printable parts. Print settings are in the assembly guide. |
| `laser/clamshell-flat-3.0mm.dxf` | Folded yoke blank — 3.0 mm mild steel, R3 walls / R1.5 lugs. |
| `renders/` | Exploded, assembled and cutaway renders + `build_report.json`. |
