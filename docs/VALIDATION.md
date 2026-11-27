# Evidence and planned validation

## Historical electrical estimate

An archived note reports a four-parallel-channel saline setup on a nominal
12 V supply. Raw instrument logs and setup details have not been recovered.
Under the assumptions of four identical branches and 12 V at their terminals,
the figures imply these equivalent per-branch values:

| Reported condition | Reported total current | Inferred branch value |
|---|---:|---:|
| No ballast | 10.8 A | 4 × 12 / 10.8 = 4.444 ohm |
| 3.9 ohm ballast per branch | 5.75 A | 4 × 12 / 5.75 − 3.9 = 4.448 ohm |

The legacy solver reported 4.93 ohm for v19 with assumed conductivity
5 S/m. The archived equivalent is about 4.4 ohm. The values are close in
scale. The equivalent includes cell effects at an operating point, so this
comparison does not calibrate the model's bulk liquid resistance or establish
the sign of its prediction error for v21 flow.

## Current evidence

- v21 geometry and digital geometry checks document the design. Print fits,
  seals, field, electrical operation and hydraulic performance await testing.
- The OpenFOAM case is a simulation of forced hydraulic flow through an
  earlier geometry. It uses no electrical or magnetic driving field.
- The v21 brine reconstruction checks arithmetic for stated inputs. It is
  one numerical reproduction of the report's operating-point table.

## Future evidence

1. Record the exact configuration, wetted dimensions, water temperature,
   conductivity, and instrument resolution. Retain raw records.
2. Compare the signed and spatially distributed gap field with a calibrated
   Hall probe. Use matching definitions for the model and the readings.
3. Characterize passive hydraulic loss by independently driving water through
   the channel with the circuit off. Record pressure difference and flow.
4. After a qualified school safety review, characterize energized cell DC
   response with independent current protection. Track temperature and
   instrument limits. The whole-cell DC curve includes both liquid and
   electrode effects.
5. At specified hydraulic heads, collect water for a timed interval and record
   pressure and flow. Include a current-off control and retain repeat trials.
   Report sample count, mean, standard deviation and anomalies.
6. If net thrust is measured, use a restrained assembly and a calibrated
   force sensor. A jet striking an external object measures momentum transfer
   to that object.
