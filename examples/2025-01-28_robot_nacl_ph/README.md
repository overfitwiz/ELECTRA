# 2025-01-28 robot NaCl/pH screen

Source: `old_data/28_01_25`

This campaign used the later robot workflow to screen pH-labeled NaCl solutions
at two NaCl levels: 50 mM and 500 mM.

Protocol:

- `s1`: 50 mM NaCl, pH 2-12 screen.
- `s2`: 50 mM NaCl repeat.
- `s3`: 500 mM NaCl, pH 2-12 screen.
- `s4`: 500 mM NaCl repeat.
- Each point follows `OCP1 -> EIS1 -> CV -> OCP2 -> EIS2`.

Included here:

- `raw_chi/s1` through `raw_chi/s4`: raw text exports, CHI macro files, binary files, quicklook PNGs, and compact series arrays.
- `transformed/transformed_s1` through `transformed/transformed_s4`: merged per-point text outputs.
- `metadata/values`: compact parameter and measured-weight arrays copied from the source `values` folder.
- `scripts/robot_data_trasforms.py`: transformation script from the source archive.
- `source_transform_readme.txt`: original transformation-script notes.

Experiment notes:

- The campaign contains 40 complete robot runs across four 10-point series.
- The transformed files combine solution labels, measured weights, programmed parameters, metadata, and aligned OCP/CV/EIS numeric data.
- Some OCP1 traces contain high-voltage artefacts at the beginning, so post-transient OCP descriptors are safer than initial OCP values.
