# Magnetide equations and model limits

## Geometry and electromagnetic forcing

The v21 report specifies an electrode gap and channel width of 40 mm, a fluid
height of 14 mm, and an active length of 120 mm. The area of one electrode face
is 0.00168 m². The liquid-flow area is 0.00056 m². Hydraulic diameter
(D_h=2wh/(w+h)) is 20.74 mm.

Local Lorentz force density is **J × B** in N/m³. Integrate it over the driven
volume to get force on the liquid. For uniformly distributed transverse current
and field, with full active coverage, **F = IBw**. The field of 0.483 T is an
unverified model input for the v21 reconstruction. Its calculation and field
statistic require a traceable run and a calibrated Hall map. The legacy
magnetic-circuit approximation alone does not establish that number.

Mean electrode current density is **J = I/(hL)**. It is approximately 0.137 and
0.182 A/cm² at 2.30 and 3.06 A respectively. At a fixed current a larger wetted
area reduces mean J and local force density. For uniform transverse field over
the entire driven length, integrated force still follows IBw.

The ideal shutoff pressure rise **F/(wh)** is 79.35 and 105.57 Pa at the same
currents, equivalent to about 8.1 and 10.8 mm of water. Flowing pressure
depends on static head, viscous losses, inlet and outlet losses, and the
electrical operating point. The old 21 Pa value is not supported by the
shutoff calculation. Motion-induced back-EMF **uBw** is just 0.173 mV at
the 5 mL/s target. Even at the previously quoted 1.8 m/s it would be about
35 mV, insufficient to account for the old pressure difference.

## Electrical reconstruction

For legacy brine inputs use sigma = 13.2 S/m and an effective conductivity
sigma_eff = sigma × (1 − theta)^n. The inherited correction is
theta = 1 − exp(−kJ), with k = 0.0006 m²/A for J in A/m². Bulk resistance is
R = w/(sigma_eff × hL) and the simplified DC relation is V_cell = 2.57 V + IR.

The 2.57 V term and theta are working assumptions. The latter varies with
current and has not been measured as a gas volume fraction. The
linear law (n = 1) gives theta about 0.560 and R about 4.10 ohm at 2.30 A,
and theta about 0.665 and R about 5.38 ohm at 3.06 A. At a given current the
Bruggeman sensitivity (n = 1.5) lowers conductivity and raises resistance
relative to the linear law. Cell power is V_cell × I and modeled solution
heating is I²R. An electrical measurement at the adapter includes additional
circuit contributions. A two-terminal DC curve measures combined response.
Independent conductivity or impedance data and a stated model are needed to
estimate the separate bulk and interface effects.

## Flow and gas interpretation

**Re = rho × u × D_h / mu** is the conventional hydraulic Reynolds number.
With 5 mL/s and illustrative brine properties rho = 1065 kg/m³,
mu = 1.05 mPa·s, conventional Re is about 188. The legacy sweep's L/D_h gate
is a screening heuristic. The square-root velocity response to B assumes
fixed current and quadratic losses. The report has no measured pressure–flow
curve for checking these assumptions.

Cheng et al. define the distinct **Re_L = sqrt(rho × B × D_h × I) / mu**.
With those same brine properties and the assumed 0.483 T, Re_L is about
4,720 at 2.30 A and 5,440 at 3.06 A. Cheng et al. identified downstream
jet breakup near Re_L = 1,500 in their particular apparatus. Liou et al.
observed the mean bubble diameter increase and then level off near 1 A/cm²
and observed a change in behavior near Re_L = 2,000 in their open channel
with titanium electrodes. v21 bubble size and electrode coverage await
observation. These thresholds describe the cited experiments.

The uniform model's Fu = IBwu is electromagnetic power transferred to the
liquid. Useful pump efficiency is Q × net pressure rise / input power at
the same operating point. Propulsive efficiency requires net thrust and
boat speed. F/P and Q/P are comparison metrics.

- [Cébron et al. 2017](https://doi.org/10.1371/journal.pone.0178599)
- [Cheng et al. 2022](https://doi.org/10.1016/j.jtice.2022.104369)
- [Liou et al. 2023](https://doi.org/10.1016/j.jtice.2023.104994)
- [Delannoy et al. 2025](https://doi.org/10.22364/mhd.61.1-2.6)
