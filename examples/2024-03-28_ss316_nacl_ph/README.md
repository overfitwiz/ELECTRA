# 2024-03-28 SS316 NaCl/pH screen

Source: `old_data/exp_28-03-24`

This campaign screened SS316 in mixed electrolyte conditions using water, NaCl,
NaOH, and HCl stock solutions.

Protocol:

- `SS316_exp1` through `SS316_exp6`: full `OCP -> EIS1 -> CV -> EIS2` runs.
- `SS316_exp7` and `SS316_exp8`: OCP-only follow-up runs with longer OCP traces.

Included here:

- `raw_chi/SS316_exp1` through `raw_chi/SS316_exp8`: raw text exports, CHI macro files, binary files, and quicklook PNGs.
- `metadata/ph_nacl_s*.npy`: measured delivered-weight arrays.
- `metadata/1.csv`: small source CSV retained from the original folder.
- `scripts/exp_codes`: original experiment scripts for the eight series.

Experiment notes:

- Series 1-6 contain 60 complete electrochemical runs in total.
- Series 7 contains 10 OCP-only runs.
- Series 8 contains 4 OCP-only runs plus one control OCP sample.
- The full runs used 40 s OCP traces; the OCP-only follow-up runs used 120 s traces.
- The raw CV data include strong current outliers, so current extrema should be inspected before using them as quantitative descriptors.
