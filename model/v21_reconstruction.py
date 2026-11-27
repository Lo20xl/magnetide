"""Reconstruct the Magnetide v21 brine table with the Python standard library.

The legacy current-dependent electrical law is evaluated at the v21 geometry.
The nominal field is an input copied from the report. See MODEL_NOTES.txt for
the source and interpretation of each assumption.
"""

from dataclasses import dataclass
from math import exp, expm1, isfinite


WIDTH_M = 0.040  # Electrode spacing and fluid-channel width.
HEIGHT_M = 0.014
ACTIVE_LENGTH_M = 0.120
ELECTRODE_AREA_M2 = HEIGHT_M * ACTIVE_LENGTH_M
FLOW_AREA_M2 = WIDTH_M * HEIGHT_M

NOMINAL_FIELD_T = 0.483  # Report input for a uniform transverse field scenario.
BRINE_CONDUCTIVITY_S_M = 13.2  # Legacy input for about 100 g/L NaCl at 25 C.
INTERFACE_VOLTAGE_V = 2.57  # Inherited constant, awaiting graphite-cell data.
GAS_FIT_M2_PER_A = 0.0006  # Legacy 0.006 per mA/cm^2, converted to A/m^2.

LINEAR_MIXTURE = 1.0
BRUGGEMAN_SENSITIVITY = 1.5
REPORT_CURRENTS = ((12.0, 2.30), (19.0, 3.06), (20.6, 3.19))


@dataclass(frozen=True)
class ModelPoint:
    current_a: float
    current_density_a_cm2: float
    gas_fit_value: float
    resistance_ohm: float
    cell_voltage_v: float
    cell_power_w: float
    joule_heat_w: float
    force_n: float
    ideal_shutoff_pressure_pa: float


def cell_voltage_and_resistance(current_a, *, exponent=LINEAR_MIXTURE):
    """Return V_cell and bulk R at an assumed steady current magnitude."""
    if not isfinite(current_a) or current_a < 0:
        raise ValueError("Current must be finite and nonnegative")
    if not isfinite(exponent) or exponent <= 0:
        raise ValueError("Conductivity-mixture exponent must be finite and positive")

    current_density_a_m2 = current_a / ELECTRODE_AREA_M2
    liquid_fraction_fit = exp(-GAS_FIT_M2_PER_A * current_density_a_m2)
    conductivity_eff = BRINE_CONDUCTIVITY_S_M * liquid_fraction_fit ** exponent
    resistance_ohm = WIDTH_M / (conductivity_eff * ELECTRODE_AREA_M2)
    return INTERFACE_VOLTAGE_V + current_a * resistance_ohm, resistance_ohm


def solve_current_a(cell_voltage_v, *, exponent=LINEAR_MIXTURE):
    """Bisect the monotone steady-DC model at a given cell-terminal voltage."""
    if not isfinite(cell_voltage_v) or cell_voltage_v < 0:
        raise ValueError("Cell voltage must be finite and nonnegative")
    if not isfinite(exponent) or exponent <= 0:
        raise ValueError("Conductivity-mixture exponent must be finite and positive")
    if cell_voltage_v <= INTERFACE_VOLTAGE_V:
        return 0.0  # Behavior of this constant-offset model only.

    clean_resistance_ohm = WIDTH_M / (BRINE_CONDUCTIVITY_S_M * ELECTRODE_AREA_M2)
    lower_a = 0.0
    upper_a = (cell_voltage_v - INTERFACE_VOLTAGE_V) / clean_resistance_ohm
    # The gas correction increases R, so the clean-liquid model brackets I above.
    for _ in range(64):
        middle_a = (lower_a + upper_a) / 2
        modeled_voltage, _ = cell_voltage_and_resistance(middle_a, exponent=exponent)
        if modeled_voltage < cell_voltage_v:
            lower_a = middle_a
        else:
            upper_a = middle_a
    return (lower_a + upper_a) / 2


def evaluate(current_a, *, exponent=LINEAR_MIXTURE):
    """Evaluate a current scenario, including force on the fluid and ideal head."""
    cell_voltage_v, resistance_ohm = cell_voltage_and_resistance(current_a, exponent=exponent)
    current_density_a_m2 = current_a / ELECTRODE_AREA_M2
    force_n = current_a * NOMINAL_FIELD_T * WIDTH_M
    return ModelPoint(
        current_a=current_a,
        current_density_a_cm2=current_density_a_m2 / 10_000,
        gas_fit_value=-expm1(-GAS_FIT_M2_PER_A * current_density_a_m2),
        resistance_ohm=resistance_ohm,
        cell_voltage_v=cell_voltage_v,
        cell_power_w=cell_voltage_v * current_a,
        joule_heat_w=current_a ** 2 * resistance_ohm,
        force_n=force_n,
        ideal_shutoff_pressure_pa=force_n / FLOW_AREA_M2,
    )


def main():
    print("Magnetide v21 | DC brine model reconstruction")
    print("Geometry: 40 x 14 x 120 mm | 0.483 T taken as an unverified scenario input")
    print("Legacy inputs: conductivity 13.2 S/m, interface drop 2.57 V, k=0.0006 m^2/A")
    print()
    print("Nominal  Report   Model   Alt.    J        F_liquid  Ideal head  Joule")
    print("(V)      (A)      (A)     (A)     (A/cm2)  (mN)      (Pa)        (W)")
    for voltage, reported_current in REPORT_CURRENTS:
        current = solve_current_a(voltage)
        alternate_current = solve_current_a(voltage, exponent=BRUGGEMAN_SENSITIVITY)
        point = evaluate(current)
        print(
            f"{voltage:5.1f}    {reported_current:5.2f}    {current:6.3f}  "
            f"{alternate_current:6.3f}  {point.current_density_a_cm2:7.4f}  "
            f"{point.force_n * 1000:8.2f}  {point.ideal_shutoff_pressure_pa:10.2f}  "
            f"{point.joule_heat_w:7.2f}"
        )
    print()
    print("Model = linear mixture, Alt. = Bruggeman exponent 1.5 with the same gas fit.")
    print("20.6 V is an archived sensitivity case outside the report's 12/19 V scope.")
    print("Cell-terminal DC assumptions omit wiring losses, PWM and current protection.")
    print("The table does not determine flow, net thrust, efficiency, or a safe test point.")


if __name__ == "__main__":
    main()
