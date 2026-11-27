# Magnetide

A **zero-dependency** analytic screen model and parametric sweep harness for a
benchtop **magnetohydrodynamic (MHD) conduction pump** driven by permanent
magnets, an OpenFOAM simulation of an earlier channel, and Blender-based
checks of the generated STL geometry.

`model/` uses the Python standard library and needs no install step.

```bash
cd model
python magnetide_predict.py
python magnetide_sweep_geom2.py
python v21_reconstruction.py
```

The [v21 reconstruction notes](model/MODEL_NOTES.txt) give inputs and limitations.
The first two commands retain the earlier screening geometry and assumptions.

## Current CAD review

[v21-r2j](design/v21r2/review-r2j/) includes the assembly and both folded
yokes as STEP, five STL files, renders, the regeneration scripts, and the
[geometry checks](design/v21r2/review-r2j/verified_geometry.json).
The exported assembly passed 17 checks, including the central bore and
solid interference checks. The [prototype fabrication pack](design/v21r2/review-r2j/fabrication/)
has named Fusion STL exports, nominal laser-cut DXFs, two bend coupons and
shop instructions. The bend tooling, terminal hardware, sealing and physical
fit still need first-article verification.

The [report figures](docs/figures/) show the field orientation, design
alternatives, CAD, power and instrumentation, and the test plan.

---

## What this is

A pump that moves saltwater with no moving parts. A DC current is driven across
a channel between electrodes while a transverse magnetic field crosses it; the
Lorentz force pushes the fluid. The pump has no impeller, drive shaft or
rotating shaft seal. Stationary joints and electrode feedthroughs still
need seals and leak testing.

The design question this repo answers is **which buildable geometry and operating
point** to choose — not "what is B in the bore". For that question a closed-form
model with explicit buildability gates is more useful than a CFD run, because you
can evaluate hundreds of candidates in a second and every candidate that fails a
gate is discarded before it costs us money.

## Evidence and model scope

[`cfd/`](cfd/) simulates externally driven hydrodynamics in the v19 flow
volume. It provides numerical estimates under prescribed boundary conditions.
It omits electromagnetic forcing, the drive circuit, and electrolysis.
See [`cfd/README.md`](cfd/README.md).

Separately, the v19 project report labelled the magnetostatic field calculation
as "CFD simulation", which was wrong — that section describes a dipole field
summation, not fluid dynamics. It is renamed accordingly.

The legacy flow, velocity and power figures are screening estimates. The
historical current observations cited in [`docs/VALIDATION.md`](docs/VALIDATION.md)
support an approximate equivalent resistance under stated assumptions.
The raw test records and a v21 electrical or hydraulic comparison remain unavailable.

## The three modelling choices that matter

**1. Electrode length and field extent are separate variables.** `L_el` sets
electrical resistance; `L_drive` sets Lorentz force. Conflating them is the most
common mistake in school-scale MHD designs — a long electrode with short magnets
pays full resistive loss across its whole length but only develops force over the
magnet footprint. Coverage below 100% means you have built a resistor with a
magnet on it, and the sweep treats that as a failed gate rather than a
performance trade-off.

**2. The bubble law lives inside the integrator.** Electrolysis bubbles form on
the electrodes and block part of the conducting area. Effective conductivity is
therefore reduced by a coverage term θ which depends on current density, and it
depends on current density *nonlinearly*, so it cannot be bolted on as a
multiplier at the end. In this model, at fixed cell voltage and fluid
parameters, widening the electrode gap reduces current density. At fixed
current, increasing wetted electrode area also reduces current density.

**3. The operating point is found by bisection on the supply rail.** A bench
supply cannot invent voltage. Given a rail, the current settles where
`V_el(I) = V_rail`, and that is found by bisecting `V_el(I)`, which is monotone
in `I`. Sweeping current instead will silently report operating points the
hardware cannot reach.

## Buildability gates

A candidate that fails any one of these is discarded, not scored:

| Gate | Reason |
|---|---|
| `L_drive / L_el ≥ 0.999` | below full coverage, force per unit resistance collapses |
| `w % 10 == 0` and `L % 20 == 0` | dimensions match the assumed tile orientation |
| `L_el / D_h ≥ 3` | heuristic for the simplified channel model |
| magnet cost ≤ budget | priced at marketplace floor, not list |
| modeled current ≤ 3.2 A | nominal scale with 0.10 Ω shunt and ±320 mV sensing range. Hardware protection is separate. |

Tilability in particular is cheap to forget and expensive to discover: a 16 mm
channel width never divides evenly by a 10 mm tile edge, so every magnet in it
needs cutting.

## Repository layout

```
model/    analytic solver, parametric sweeps, geometry sweeps — pure stdlib
cfd/      OpenFOAM v2512 case simulating v19 hydraulics (+ run.sh, logs, samples)
hull/     Blender scripts (import bpy): hull/nacelle generation + STL verification
stl/      v19 printed geometry (24 files)
docs/     model assumptions, validation, design history
```

The analytic model ranks candidate geometries and the CFD case simulates one
earlier geometry. Any pressure-drop comparison requires matching channel
geometry, flow rate, fluid properties, and tap positions. A pressure drop is
reported in Pa. A hydraulic resistance also needs the associated flow rate.

`hull/` requires Blender and is not part of the solver. It is included because
`measure.py`, `profile.py` and `verify_nacelle.py` do something worth keeping:
they **measure the generated STLs** — bisecting real apertures, printing material
profiles along probe lines — rather than asserting success from a clean exit
code. A checker that says "pass" is not a measurement.

## Validation

The model gave **4.93 Ω** for an assumed v19 geometry and electrolyte.
The archived branch-current equivalent is about **4.4 Ω**, using the nominal
12 V and equal branches. This historical comparison does not establish model
accuracy for v21. Derivation in [`docs/VALIDATION.md`](docs/VALIDATION.md).

## Assumptions, all of them wrong to some degree

Full list with reasoning in [`docs/ASSUMPTIONS.md`](docs/ASSUMPTIONS.md).
The load-bearing ones:

- `κ_v = 0.80` velocity derate — an empirical fudge, not a derived constant.
- Uniform perpendicular `B`, `j` and `U` in a brick-shaped control volume.
- Bubble coverage as the sole conductivity correction.
- The electrochemical overpotential term is a constant `E_chem`.
- No Hartmann braking and no back-EMF reduction in the momentum balance.

The legacy speed scaling `v ∝ √B` assumes fixed current, dominant quadratic
losses and negligible static head. Compare pressure and flow across operating
points before extrapolating.

## Archived screening configuration (v20)

This screening case used a **20 mm fluid height × 40 mm electrode gap ×
120 mm nominal active length**, 48 N52 tiles, and graphite electrodes.
The archived v20 notes describe several geometries. This table shows the
20 mm height scenario at a modeled 12 V cell voltage:

| Fluid | σ (S/m) | I | B | Q | Q/W |
|---|---|---|---|---|---|
| seawater | 5.0 | 1.80 A | 382 mT | 117 ml/s | 5.42 |
| brine | 7.0 | 2.25 A | 382 mT | 131 ml/s | 4.85 |
| strong brine | 10 | 2.81 A | 382 mT | 146 ml/s | 4.35 |

These are outputs of the legacy screening model. Use the [v21 specification](docs/V21-FINAL-SPEC.md)
and [equations](docs/EQUATIONS.md) for the geometry and assumptions of the later report.

For the modeled conditions, widening the electrode gap from 16 mm to
40 mm decreases current density from 133 to 75 mA/cm². The implied gas
correction changes from 0.55 to 0.36 under the legacy empirical fit and
awaits experimental calibration.

## Safety

Energizing chloride electrolyte can form hydrogen and chlorine or dissolved
oxidants. The school laboratory risk assessment determines whether testing
can proceed and what exposure, ignition, electrical, and temperature controls
are required. See the [NIOSH chlorine guide](https://www.cdc.gov/NIOSH/NPG/npgd0115.html)
and [DOE hydrogen safety guidance](https://www.energy.gov/cmei/fuels/safe-use-hydrogen).

## Status

Stage: **v21-r2j engineering review.** No verified v21 bench performance is
available. The v19 STLs and the [r2i package](design/v21r2/release-r2i/)
document earlier iterations.

## Provenance

Written as a student project. Developed with substantial AI assistance from
Mimo, DeepSeek, Codex and Claude — including the model formulation, the sweep
harness, the buildability gates and this documentation. Those systems are
recorded here as tools used, in the same sense that the Blender build and the
Python interpreter are tools used; authorship and citation attribution rest with
the human maintainer, per this file's `CITATION.cff`.

## License

MIT. See [`LICENSE`](LICENSE).
