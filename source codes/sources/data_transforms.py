import numpy as np
import pandas as pd
import os
import re
def list_files_txt(directory):
    file_list_txt = [f for f in os.listdir(f'{directory}/') if f[-4:]=='.txt']
    return file_list_txt
    
def filter_filenames(directory, number, list_of_experiments):
    filtered_names = []
    for l in list_of_experiments:
        filtered_names.append(
            f"{directory}/{l}_{number}.txt"
        )
    return filtered_names

def find_skiprows(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Find the last line that is not empty
    last_line = next(line for line in reversed(lines) if line.strip())

    # Count the number of columns
    num_columns = last_line.count(',') + 1

    # Find the first line that matches this column count
    for i, line in enumerate(lines):
        if i > 0:
            if line.count(',') + 1 == num_columns:
                return i  # This is the number of lines to skip

    return 0  # Default to 0 if no valid line is found

def read_lines_from_file(file_path, num_lines):
    """
    Reads the specified number of lines from a text file and returns them as a single string with line breaks.
    
    :param file_path: Path to the text file.
    :param num_lines: Number of lines to read.
    :return: A string containing the read lines with line breaks.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = [next(file) for _ in range(num_lines)]
        return ''.join(lines)
    except (StopIteration, FileNotFoundError) as e:
        return f"Error: {e}"


# Create metadata
def extract_ocp_metadata(raw_text):
    lines = raw_text.split("\n")
    
    # Extract date and time
    date_time = lines[0].strip()
    
    # Extract experimental parameters
    params = {}
    param_keys = [
        "Sample Interval (V)", "Run Time (sec)"
    ]
    
    for line in lines:
        for key in param_keys:
            if key in line:
                value = line.split("=")[1].strip()
                params[key] = value
    
    # Format output
    formatted_output = [
        #f"OCP Metadata:",
        f"Date & Time: {date_time}",
        "Experimental Parameters:"
    ]
    formatted_output.extend([f"{key}: {value}" for key, value in params.items()])
    
    return "\n".join(formatted_output)

def extract_cv_metadata(raw_text):
    lines = raw_text.split("\n")
    
    # Extract date and time
    date_time = lines[0].strip()
    
    # Extract number of segments
    segment_line = next((line for line in lines if "Segment =" in line), None)
    num_segments = re.search(r"\d+", segment_line).group() if segment_line else "N/A"
    
    # Extract experimental parameters
    params = {}
    param_keys = [
        "Init E (V)", "High E (V)", "Low E (V)", "Final E (V)", "Scan Rate (V/s)",
        "Sample Interval (V)", "Quiet Time (sec)", "Sensitivity (A/V)"
    ]
    
    for line in lines:
        for key in param_keys:
            if key in line:
                value = line.split("=")[1].strip()
                params[key] = value
    
    # Format output
    formatted_output = [
        #f"CV Metadata:",
        f"Date & Time: {date_time}",
        f"Number of Segments: {num_segments}",
        "Experimental Parameters:"
    ]
    formatted_output.extend([f"{key}: {value}" for key, value in params.items()])
    
    return "\n".join(formatted_output)

def extract_eis_metadata(raw_text):
    lines = raw_text.split("\n")
    
    # Extract date and time
    date_time = lines[0].strip()
    
    # Extract experimental parameters
    params = {}
    param_keys = [
        "Init E (V)", "High Frequency (Hz)", "Low Frequency (Hz)", "Amplitude (V)", "Quiet Time (sec)"
    ]
    
    for line in lines:
        for key in param_keys:
            if key in line:
                value = line.split("=")[1].strip()
                params[key] = value
    
    # Format output
    formatted_output = [
        #f"EIS Metadata:",
        f"Date & Time: {date_time}",
        "Experimental Parameters:"
    ]
    formatted_output.extend([f"{key}: {value}" for key, value in params.items()])
    
    return "\n".join(formatted_output)


def combine_meta(directory,list_of_experiments, exp_number):
    list_of_experiments = list_of_experiments
    combined_meta = ''
    for i,exp in enumerate(list_of_experiments):
        file = filter_filenames(directory,exp_number,list_of_experiments )[i]
        skip = find_skiprows(file)
        meta = read_lines_from_file(file,skip)
        if 'ocp' in exp:
            prefix = f"Metadata of {exp}\n"
            filtered_meta = extract_ocp_metadata(meta)
        elif 'cv' in exp:
            prefix = f"Metadata of {exp}\n"
            filtered_meta = extract_cv_metadata(meta)
        elif 'eis' in exp:
            prefix = f"Metadata of {exp}\n"
            filtered_meta = extract_eis_metadata(meta)
        combined_meta += prefix
        combined_meta += f'{filtered_meta} \n\n'
    return combined_meta
    
def combine_experimental_data(directory,list_of_experiments, exp_number):
    data_full = [] 
    list_of_experiments = list_of_experiments
    for i,exp in enumerate(list_of_experiments):
        file = filter_filenames(directory,exp_number, list_of_experiments)[i]
        skip = find_skiprows(file)
        data = pd.read_csv(file, skiprows=skip)
        data = data.add_suffix(f"_{exp}")
        data_full.append(data)
    final_data = pd.concat(data_full, axis=1)
    #final_data
    return final_data

def extract_data_from_arrays(directory, exp_number):
    weights_file = [f for f in os.listdir(directory) if 'weights' in f][0]
    parameters_file = [f for f in os.listdir(directory) if 'parameters' in f][0]
    weights = np.load(f'{directory}/{weights_file}')[exp_number,:]*-1.5
    parametes_created = np.load(f'{directory}/{parameters_file}')[:,exp_number]
    formatted_output = [
        f"Weights Measured: {weights}",
        f"Parameters Set: {parametes_created}",
    ]
    return "\n".join(formatted_output)

def generate_output(directory, list_of_experiments, exp_number, list_of_solution, savename):
    final_data = ''
    final_data += f'Solutions {list_of_solution}\n'
    final_data += extract_data_from_arrays(directory, exp_number)
    final_data += '\n\n'
    # Capture metadata lines count
    list_of_experiments = list_of_experiments
    metadata_content = final_data + combine_meta(directory, list_of_experiments, exp_number) + '\n\n'
    metadata_lines = metadata_content.count('\n')  # Count number of lines before DataFrame extraction
    
    # Write metadata info as the first line
    final_data = f"metadata lines: {metadata_lines}\n" + metadata_content
    
    # Extract dataframe and append as CSV
    df = combine_experimental_data(directory,list_of_experiments, exp_number)  # Assuming it returns a pandas DataFrame
    
    # Save to file
    with open(savename, 'w', encoding='utf-8') as f:
        f.write(final_data)  # Write text data first
        f.write("\n")  # Separate text and CSV data
        df.to_csv(f, index=False)  # Append dataframe as CSV
    