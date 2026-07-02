# Source Codes

This folder collects the software source files referenced by the ELECTRA manuscript and related archived experiment-control sources from `old_data`.

## Contents

- `sources/epx1.py` - Host-side experimental campaign script. It coordinates the CHI 760e/HardPotato measurement workflow, pump control, stage motion, mass readings, solution transfer, draining, and cleaning steps for an automated NaCl/pH experiment sequence.
- `sources/PumpDriver.py` - Arduino pump-control helper using `pyfirmata`.
- `sources/StageDrive.py` - G-code/serial stage-control helper for the printer-based motion stage.
- `sources/weight_complete.py` - Serial load-cell readout helper that averages recent valid mass readings.
- `sources/utils.py` - Pump-cleaning helper copied from the archived robot experiment sources.
- `sources/data_transforms.py` - Post-processing helper for CHI text exports. It extracts OCP, CV, and EIS metadata, combines numerical traces, adds measured weights and programmed recipe parameters from NumPy arrays, and writes merged output files.
- `walkthrough/transforms.md` - Walkthrough describing the data transformation workflow and the main functions in `data_transforms.py`.
- `experiment_scripts/2024-03-28_pH_NaCl/` - NaCl/pH experiment-control scripts using the CHI/HardPotato workflow.
- `experiment_scripts/2024-04-03_Erica_exp/` - April 2024 experiment-control scripts, preparation script, and load-cell helper.
- `experiment_scripts/2025-01-20_robot/` - January 20, 2025 robot campaign script and local driver/helper modules.
- `experiment_scripts/2025-01-28_robot/` - January 28, 2025 robot campaign script and local driver/helper modules.
- `experiment_scripts/2025-02-11_robot/` - February 11, 2025 robot campaign script and local driver/helper modules.
- `experiment_scripts/2025-02-12_robot/` - February 12, 2025 robot campaign script and local driver/helper modules.
- `experiment_scripts/2025-02-13_robot/` - February 13, 2025 robot campaign script and local driver/helper modules.

## Purpose

These files document the host-control, pump-control, stage-control, load-cell readout, CHI/HardPotato experiment-control, and data-transformation software associated with the automated corrosion-testing workflow described in the manuscript.
