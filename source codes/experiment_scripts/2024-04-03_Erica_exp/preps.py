# -*- coding: utf-8 -*-
"""
Created on Wed Apr  3 14:32:50 2024

@author: Administrateur
"""

import hardpotato as hp
import softpotato as sp
import sys
import CHI_Potentiostat as CHIps
from CHI_Potentiostat_760e import CHIpotentiostat # Correct
model = 'chi760e'
path = 'C:/EricA/chi/chi760e.exe' 
folder ='C:/Users/Administrateur/Desktop/Aleksei/Erica_exp_03-04-24/CHI_Data/SS316L_exp1'
#'C:/EricA/CHI_Data/SS316_exp6'
hp.potentiostat.Setup(model, path, folder)


ttot = 1        # s, total time
dt = 0.1       # s, time increment
fileName = 'test' # base file name for data file
header = 'OCP'   # header for data file
ocp = hp.potentiostat.OCP(ttot, dt, fileName, header)
ocp.run()
time.sleep(3)

Eini = 0     # V, initial potential
Ev1 = -1.5     # V, first vertex potential
Ev2 = 1.8    # V, second vertex potential
Efin = 0    # V, final potential
sr = 0.05      # V/s, scan rate
dE = 0.005      # V, potential increment
nSweeps = 3     # number of sweeps
sens = 5e-2    # A/V, current sensitivity

fileName = 'testcv' # base file name for data file
header = 'CV'   # header for data file

    # Initialize experiment:
cv = hp.potentiostat.CV(Eini, Ev1,Ev2, Efin, sr, dE, nSweeps, sens, fileName, header)
    # Run experiment:
cv.run()

from weight_complete import weight
from concurrent.futures import ThreadPoolExecutor

import time 
import PumpDriver as pumpdriver
pumpdriver.Pump.connectArduino(comNum='COM5')


# Set stage
import StageDrive as SD
SD.StageControl.connectStage(comNum='COM6')
stage_instance = SD.StageControl()

feedrate_x = 100
feedrate_y = 100
feedrate_z = 100
stepDistance_x = 15
stepDistance_y = 15
upHeight_z = 10
x_pos = 100
y_pos = 100
z_pos = 2
points_x = 10
points_y = 10
stage_instance.setStage(feedrate_x, feedrate_y, feedrate_z, stepDistance_x, stepDistance_y, upHeight_z)
stage_instance.homeStage()
stage_instance.zMoveto(10, move_finish = True)

stage_instance.xyMoveto( 15, 30, move_finish = True)

stage_instance.zMoveto(1.2, move_finish = True)


pump = pumpdriver.Pump()
pump.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 20)
pump.runPump()

pump = pumpdriver.Pump()
pump.setPump(pump_control_pin= 2, pump_speed= 1, pump_time= 2)
pump.runPump()

pump_w = pumpdriver.Pump()
pump_w.setPump(pump_control_pin= 2, pump_speed= 1, pump_time= 40)
pump_w.runPump()
time.sleep(20)
pump_bc = pumpdriver.Pump()
pump_bc.setPump(pump_control_pin= 9, pump_speed= 1, pump_time= 25)
pump_bc.runPump()
time.sleep(10)
pump_co = pumpdriver.Pump()
pump_co.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 20)
pump_co.runPump()
time.sleep(20)
print('Cleaning finished...')


def pump_and_weight(t,pin):
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Submit weight sensor activation to run immediately
        future_weight = executor.submit(weight, t + 6)
        
        # Submit pump activation to run with a 2-second delay
        future_pump = executor.submit(lambda: delayed_pump_activation(t,pin))

        weight_result = future_weight.result()
        pump_result = future_pump.result()

        print(weight_result)
        return weight_result

def delayed_pump_activation(t,pin):
    pump = pumpdriver.Pump()
    pump.setPump(pump_control_pin= pin, pump_speed= 1, pump_time= t)
    # Wait for 2 seconds before activating the pump
    time.sleep(4)
    # Activate the pump
    return pump.runPump()

pump_and_weight(10,9)

pump = pumpdriver.Pump()
pump.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 20)
pump.runPump()
