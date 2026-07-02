# 2024-04-03 SS316L NaCl/pH screen

Source: `old_data/exp_03-04-24`

This campaign repeated and extended the NaCl/pH screening on SS316L. The cleaned
example includes the six complete 10-point series.

Protocol:

- `SS316L_exp1` through `SS316L_exp6`: full `OCP -> EIS1 -> CV -> EIS2` runs.

Included here:

- `raw_chi/SS316L_exp1` through `raw_chi/SS316L_exp6`: raw text exports, CHI macro files, binary files, and quicklook PNGs.
- `metadata/params`: programmed parameter arrays for experiments 1-6.
- `metadata/weights`: measured weight arrays for experiments 1-6.
- `processed/agg_values.csv`: aggregated estimated NaCl/NaOH/HCl concentrations.
- `processed/agg_values_ocp.csv`: aggregated composition table with OCP clustering results.
- `figures/OCP*.png`: existing OCP clustering and cluster-view figures.
- `scripts`: original experiment, preparation, and weight-processing scripts.

Experiment notes:

- The campaign contains 60 complete electrochemical runs.
- OCP clustering was performed after skipping the first 50 OCP points.
- The original and standardized OCP data were clustered into three DBSCAN classes.
- `Exp6-failed` was left out because the summary notes identify `SS316L_exp1` through `SS316L_exp6` as the complete campaign.
- Some EIS traces show very large impedance ranges or low-frequency sign irregularities and should be inspected before fitting.
