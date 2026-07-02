# -*- coding: utf-8 -*-
"""
Created on Tue Feb  6 09:41:26 2024

@author: Administrateur
"""
import serial
import time
import sys

def weight(time_run=5, threshold=-300):  # Added threshold parameter with a default value
    ser = serial.Serial('COM7',  57600, timeout=1)
    t = 0
    weights = []
    t0 = time.time()
    while (time.time() - t0) < time_run:
        t += 1
        try:
            line = ser.readline().decode('utf-8').strip()
            print(line)
            weight_read = float(line)  # Attempt to convert the line to float
            weights.append(weight_read)
            if weight_read <= threshold:  # Check if the read weight is above the threshold
                print(f"Threshold reached: {weight_read}")
                ser.close()
                sys.exit("Not enough solution for the cell")
                break  # Exit the loop if threshold is reached
        except Exception as e:
            print(f"Error reading or converting weight: {e}")
            pass

    ser.close()

    if weights:  # Make sure there is at least one valid weight reading
        return sum(weights[-10:]) / 10  # Return the average of the last 10 readings
    else:
        return 0  # Return 0 if no valid readings were obtained