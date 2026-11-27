# Magnetide v21 — Model baseline and CAD review

The original v21 geometry defines the model baseline. The current
[r2j CAD candidate](../design/v21r2/review-r2j/) defines the nominal dimensions
for engineering review. All performance figures are modeled. Supplier quotes,
fabricator review, and physical verification are pending. The budget cap is
Rp1,000,000.

## 1. Geometry (mm)

| Quantity | Value |
|---|---|
| Fluid height h | 14 |
| Channel width w (electrode gap) | 40 |
| Active electrode length assumed in model | 120 (6 stations × 20) |
| Coverage assumed in model | 100% |
| Wall | 1.5 printed |
| Magnetic gap g | 17 |
| Dh | 20.7 → Le/Dh = 5.8 (gate ≥ 3 ✓) |
| Tilability | w = 40 ✓, Le = 120 ✓ |
| Outlet | **straight** (α0 = 1). Delannoy 2025 measured 0.2 m/s with a diverging outlet vs 0.3 m/s without — recirculation in the diffuser. No expanding nozzle. |
| r2j inlet | 48 × 30 mm mouth tapering to the 40 × 14 mm bore over 18 mm of passage. The pegs extend beyond that distance. |

## 2. Magnets & yoke

| Quantity | Value |
|---|---|
| Tiles | 96× N52 20×10×5 (6 stations × 2 poles × 4 across × 2 deep) |
| Block lm | 10 mm |
| Cost @ Rp6,325 | Rp607,200 |
| r2j yoke | 3 mm low-carbon steel clamshell in CAD. Flat pattern, fold relief, and tooling require shop review. |
| Magnet retention | Printed trays locate the tiles. Check actual tile and print tolerances and select a retention system for the intended environment. |
| Assumed transverse gap field | 483 mT input to the reconstruction. Verify its spatial distribution on the actual assembly. |

Why thin: thickening 10→20 mm buys field sublinearly and costs 96 more
tiles (Rp607k, over budget). Length pays linearly; thickness saturates.
(Sim note: your Halbach trials losing is consistent with g/tile ≈ 0.85 —
enhancement decays as exp(−2πg/λ) and the ripple wastes power. Parallel
poles, uniform gap, matched tile pairs.)

## 3. Electrodes & supply

| Quantity | Value |
|---|---|
| Graphite plates | Two 124 × 16 × 2 mm plates in r2j. The model uses a 120 × 14 mm active area per plate. |
| Modeled cell voltage | 12 or 19 V DC at the cell terminals |
| Modeled steady current at 19 V | About 3.06 A under the legacy fit. Hardware peaks, shunt dissipation, and input headroom require verification. |
| Wiring | One graphite anode and one cathode spanning 6 magnetic stations. Check each installed field vector and verify the current polarity independently. |

## 4. Fluid

Strong brine is modeled at about 100 g/L NaCl with σ = 13.2 S/m at 25 °C.
Conductivity and temperature need measurement in the actual solution. A model
row using a seawater-like conductivity does not constitute a test in seawater.

## 5. Predicted performance (MODELLED)

| Condition | I | F | P | F/P |
|---|---|---|---|---|
| Brine, 12 V at cell | 2.30 A | 44.44 mN | 27.6 W | 1.61 mN/W |
| Brine, 19 V at cell | 3.06 A | 59.12 mN | 58.1 W | 1.02 mN/W |
| Brine, 20.6 V historical sensitivity | 3.19 A | 61.63 mN | 65.7 W | 0.94 mN/W |
| Seawater-like model, 19 V at cell | 1.90 A | 36.71 mN | 36.1 W | 1.02 mN/W |

The ideal shutoff pressure from F/560 mm² is about 79 Pa and 106 Pa at 12 V
and 19 V, respectively. This corresponds to about 8.1 and 10.8 mm of water.
The actual pressure–flow curve and net thrust require measurements. The
20.6 V row is outside the planned 12/19 V scope. See [equations](EQUATIONS.md).

## 6. BOM (Rp, marketplace floor)

| Item | Rp |
|---|---|
| 96× N52 | 607,200 |
| Electronics | ~110,100 (indicative prices) |
| Steel, graphite, terminals, seals, fabrication, protection and test materials | Quotes pending |
| TOTAL | Pending full bill and quotes |

The graphite estimate and remaining fabrication and electrical costs still
need supplier quotes. Check the complete bill against the project cap.

## 7. Verification sequence

1. Review the folded yokes, end retention, terminal geometry, actual parts,
   and seals with the fabricator and supervising laboratory.
2. Verify dry fit and electrical isolation, check field direction, and
   complete unpowered leak testing before requesting powered tests.
3. Characterize the complete electrode cell under an approved procedure.
   A DC curve gives the combined response. Separating components needs
   independent data or explicit fitting assumptions.
4. Measure pressure and timed flow at recorded heads. Use a calibrated
   restrained-force setup for any net thrust test. Record replicates,
   standard deviation, and current-off controls.

## 8. Hazards

Energized chloride electrolyte may generate chlorine at the anode and
hydrogen at the cathode, and produces conductive liquid near the electronics.
The school laboratory risk assessment determines whether energized tests can
proceed and defines exposure controls, independent overcurrent protection,
instrumented temperature checks, and the shutdown procedure. The magnet pack
also requires a controlled assembly plan for pinch and chipping hazards.
