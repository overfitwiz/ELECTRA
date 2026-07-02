# -*- coding: utf-8 -*-
"""
Created on Tue Mar 26 09:18:29 2024

@author: Administrateur
"""

# -*- coding: utf-8 -*-
"""
Created on Tue Mar 19 15:29:49 2024

@author: Administrateur
"""

import hardpotato as hp
import softpotato as sp
import sys
import CHI_Potentiostat as CHIps
from CHI_Potentiostat_760e import CHIpotentiostat # Correct
model = 'chi760e'
path = 'C:/EricA/chi/chi760e.exe' 
folder ='C:/Users/Administrateur/Desktop/Aleksei/Erica_exp_03-04-24/CHI_Data/SS316L_exp6'
hp.potentiostat.Setup(model, path, folder)
from utils import *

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

low_pos = 1.15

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

def clean():
    print('Start Cleaning...')
    time.sleep(1)
    pump_w = pumpdriver.Pump()
    pump_w.setPump(pump_control_pin= 2, pump_speed= 1, pump_time= 40)
    pump_w.runPump()
    time.sleep(20)
    pump_bc = pumpdriver.Pump()
    pump_bc.setPump(pump_control_pin= 9, pump_speed= 1, pump_time= 25)
    pump_bc.runPump()
    time.sleep(10)
    pump_co = pumpdriver.Pump()
    pump_co.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 23)
    pump_co.runPump()
    time.sleep(22)
    print('Cleaning finished...')

def cycle(x,y,t1=0,t2=0,t3=0,t4=0,t5=0,t6=0,t7=0,ocp=None,eis1=None,cv=None,eis2=None):
    # Move to position and lower
    stage_instance.xyMoveto( x, y, move_finish = True) #
    time.sleep(2)
    stage_instance.zMoveto(low_pos, move_finish = True)
    time.sleep(6)
    
    # Mix solutions
    if t1 != 0:
        w1 = pump_and_weight(t1,2)
    else:
        w1 = 0
    if t2 != 0:
        w2 = pump_and_weight(t2,3)
    else:
        w2 = 0
    if t3 != 0:
        w3 = pump_and_weight(t3,4)
    else:
        w3 = 0
    if t4 != 0:
        w4 = pump_and_weight(t4,5)
    else:
        w4 = 0
    if t5 != 0:
        w5 = pump_and_weight(t5,6)
    else:
        w5 = 0
    if t6 != 0:
        w6 = pump_and_weight(t6,7)
    else:
        w6 = 0
    if t7 != 0:
        w7 = pump_and_weight(t7,8)
    else:
        w7 = 0
    
    # Pump to cell
    pump_cell = pumpdriver.Pump()
    pump_cell.setPump(pump_control_pin= 9, pump_speed= 1, pump_time= 25)
    pump_cell.runPump()
    time.sleep(27)
    

    # Run Electrochemistry
    #OCP
    ttot = 40        # s, total time
    dt = 0.1       # s, time increment
    fileName = ocp # base file name for data file
    header = 'OCP'   # header for data file
    ocp = hp.potentiostat.OCP(ttot, dt, fileName, header)
    ocp.run()
    time.sleep(3)
    
    #EIS1
    # Experimental parameters:
    Eini = 0     # V, initial potential
    low_freq = 10      # V, first vertex potential
    high_freq = 100000     # V, second vertex potential
    amplitude = 0.02    # V, final potential
    sens = 1e-6      # V/s, scan rate
    qt = 2     # V, potential increment
    fileName = eis1 # base file name for data file
    header = 'EIS'   # header for data file
    # Initialize experiment:
    eis = hp.potentiostat.EIS(Eini=Eini, low_freq=low_freq, high_freq=high_freq, amplitude=amplitude, 
                  sens=1e-6, fileName=fileName, header='EIS')
    # Run experiment:
    eis.run()
    time.sleep(3)
    
    #CV
    #Run CV
    Eini = 0     # V, initial potential
    Ev1 = -1.5     # V, first vertex potential
    Ev2 = 1.8    # V, second vertex potential
    Efin = 0    # V, final potential
    sr = 0.05      # V/s, scan rate
    dE = 0.005      # V, potential increment
    nSweeps = 3     # number of sweeps
    sens = 5e-2    # A/V, current sensitivity
    
    fileName = cv # base file name for data file
    header = 'CV'   # header for data file
    
        # Initialize experiment:
    cv = hp.potentiostat.CV(Eini, Ev1,Ev2, Efin, sr, dE, nSweeps, sens, fileName, header)
        # Run experiment:
    cv.run()
    time.sleep(2)
    
    #EIS2
    # Experimental parameters:
    Eini = 0     # V, initial potential
    low_freq = 10      # V, first vertex potential
    high_freq = 100000     # V, second vertex potential
    amplitude = 0.02    # V, final potential
    sens = 1e-6      # V/s, scan rate
    qt = 2     # V, potential increment
    fileName = eis2 # base file name for data file
    header = 'EIS'   # header for data file
    # Initialize experiment:
    eis = hp.potentiostat.EIS(Eini=Eini, low_freq=low_freq, high_freq=high_freq, amplitude=amplitude, 
                  sens=1e-6, fileName=fileName, header='EIS')
    # Run experiment:
    eis.run()
    time.sleep(3)
    # Pump out
    pump_remove = pumpdriver.Pump()
    pump_remove.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 25)
    pump_remove.runPump()
    time.sleep(27)
    
    clean()
    time.sleep(2)
    stage_instance.zMoveto(7, move_finish = True)
    time.sleep(3)

    return (w1,w2,w3,w4,w5,w6,w7)




import numpy as np

series_1 = np.array([
      [30,30,20,10, 0,40,30,20,10, 0], # H2O
      [ 0, 0, 0, 0, 0,10,20,30,40,50], # 2M NaCl
      [ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], # NaOh pH 13
      [20,20,30,40,50, 0, 0, 0, 0, 0], # 10mM NaCl
      [ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], # NaOH pH 10
      [ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], # HCl pH 2
      [ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0] # HCl pH 4
      ])
series_1 = series_1*0.7
print(series_1.shape)
print(series_1.sum(axis=0))



x_list = np.repeat((20), 10)
print(x_list)
y_list= np.linspace(50,140,10)
print(y_list)
n_exp=10
weights=[]
for i in range(n_exp):
    weights.append(
    cycle(x_list[i],y_list[i],t1=series_1[0,i],t2=series_1[1,i],t3=series_1[2,i],t4=series_1[3,i],t5=series_1[4,i],t6=series_1[5,i],t7=series_1[6,i],ocp=f'ocp_{i}',eis1=f'eis1_{i}',cv=f'cv_{i}',eis2=f'eis2_{i}')
    )
weights_arr=np.array(weights)
np.save('weights/exp6.npy', weights_arr)
np.save('params/exp6.npy', series_1)
print("Experiment finished")