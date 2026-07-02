# 2025-02-11 robot carbonate/bicarbonate screen

Sources:

- Raw campaign files: `old_data/docs/docs/experiments/sources/robot11022025`
- Hardware description: `old_data/11_02_25/Description.txt`

This campaign used the robot workflow to screen carbonate/bicarbonate mixtures.

Protocol:

- `s1`: 0.05 M NaHCO3 / 0.05 M Na2CO3 mixture series.
- `s2` and `s2-2`: 0.5 M NaHCO3 / 0.5 M Na2CO3 mixture series, stored as a split run.
- Each point follows `OCP1 -> EIS1 -> CV -> OCP2 -> EIS2`.

Included here:

- `raw_chi/s1`, `raw_chi/s2`, and `raw_chi/s2-2`: raw text exports, CHI macro files, binary files, and quicklook PNGs.
- `scripts`: original experiment and hardware-control scripts.
- `docs/hardware_description.txt`: source hardware description for the robot platform.

Experiment notes:

- The parsed campaign contains 21 complete points: 11 in `s1`, 7 in `s2`, and 3 in `s2-2`.
- Series 1 sweeps from 0.05 M NaHCO3 to 0.05 M Na2CO3.
- Series 2 sweeps from 0.5 M NaHCO3 to 0.5 M Na2CO3.
- Several carbonate/bicarbonate EIS traces contain very large impedance values and should be checked before fitting.
