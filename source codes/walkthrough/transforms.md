
# robot_data_transforms.py

Experimental Data Transformation Script
Overview
This Python script automates the processing, extraction, and combination of electrochemical experiment data — specifically for techniques such as:

OCP (Open Circuit Potential)

CV (Cyclic Voltammetry)

EIS (Electrochemical Impedance Spectroscopy)

It reads raw .txt files exported from electrochemical measurement instruments, extracts both metadata (experimental conditions) and numerical data, merges them, and saves the results as a single structured text + CSV file.

| Function                                                                                  | Description                                                                                           |
| ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `list_files_txt(directory)`                                                               | Lists all `.txt` files in the given directory.                                                        |
| `filter_filenames(directory, number, list_of_experiments)`                                | Builds paths to experiment data files using a base directory, experiment list, and experiment number. |
| `find_skiprows(file_path)`                                                                | Determines how many header lines to skip before numeric data begins.                                  |
| `read_lines_from_file(file_path, num_lines)`                                              | Reads a specified number of lines (metadata portion) from a file.                                     |
| `extract_ocp_metadata(raw_text)`                                                          | Parses OCP experiment metadata (e.g., sample interval, run time).                                     |
| `extract_cv_metadata(raw_text)`                                                           | Parses CV experiment metadata (e.g., potentials, scan rate, sensitivity).                             |
| `extract_eis_metadata(raw_text)`                                                          | Parses EIS experiment metadata (e.g., frequency range, amplitude, quiet time).                        |
| `combine_meta(directory, list_of_experiments, exp_number)`                                | Collects and combines metadata from multiple experiment types.                                        |
| `combine_experimental_data(directory, list_of_experiments, exp_number)`                   | Combines numeric data from multiple experiments into a single DataFrame.                              |
| `extract_data_from_arrays(directory, exp_number)`                                         | Loads numerical arrays (weights, parameters) from `.npy` files.                                       |
| `generate_output(directory, list_of_experiments, exp_number, list_of_solution, savename)` | Creates the final output file, merging metadata, parameters, and combined data.                       |

Input Requirements
Directory Contents
The working directory should contain:
.txt files named according to the pattern:
<experiment_name>_<experiment_number>.txt
Optionally, NumPy array files:

Expected File Structure

Each .txt file should include:

Metadata section — experiment setup and parameters (header lines).

Data section — comma-separated numeric data table.

🚀 Usage Example
from transform_script import generate_output

# Define input parameters
directory = "data"
list_of_experiments = ["ocp", "cv", "eis"]
exp_number = 1
list_of_solution = ["NaCl", "KCl"]  # Predefined experimental solutions
savename = "transformed_data.txt"

# Run the transformation
generate_output(directory, list_of_experiments, exp_number, list_of_solution, savename)

📄 Output Format

The output file (transformed_data.txt) will contain:
metadata lines: 42
Solutions ['NaCl', 'KCl']
Weights Measured: [ ... ]
Parameters Set: [ ... ]

Metadata of ocp
Date & Time: 2025-10-05 14:12:00
Experimental Parameters:
Sample Interval (V): 0.001
Run Time (sec): 300

Metadata of cv
Date & Time: 2025-10-05 14:45:00
Number of Segments: 3
Experimental Parameters:
Init E (V): -0.2
High E (V): 0.8
...

<blank line>

Ewe/V_ocp, Time/s_ocp, Current/A_cv, Potential/V_cv, ...
0.001, 0.0, 0.002, -0.198, ...
...
