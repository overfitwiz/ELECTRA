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
import numpy as np
import pandas as pd
import hardpotato as hp
import softpotato as sp
import sys
import CHI_Potentiostat as CHIps
from CHI_Potentiostat_760e import CHIpotentiostat # Correct
model = 'chi760e'
path = 'C:/EricA/chi/chi760e.exe' 
folder ='C:/Users/Administrateur/Desktop/Aleksei/robot13022025/CHI_Data/s2/'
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

low_pos = 0.2

def pump_and_weight(t, pin, pump_speed=1):
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Submit weight sensor activation to run immediately
        future_weight = executor.submit(weight, t + 6)
        
        # Submit pump activation to run with a 2-second delay
        future_pump = executor.submit(lambda: delayed_pump_activation(t, pin, pump_speed))

        weight_result = future_weight.result()
        pump_result = future_pump.result()

        print(weight_result)
        return weight_result

def delayed_pump_activation(t, pin, pump_speed):
    pump = pumpdriver.Pump()
    pump.setPump(pump_control_pin=pin, pump_speed=pump_speed, pump_time=t)
    # Wait for 4 seconds before activating the pump
    time.sleep(4)
    # Activate the pump
    return pump.runPump()


def clean(water_pump_pin=8):
    print('Start Cleaning...')
    time.sleep(1)
    pump_w = pumpdriver.Pump()
    pump_w.setPump(pump_control_pin= water_pump_pin, pump_speed= 1, pump_time= 30)
    pump_w.runPump()
    time.sleep(20)
    pump_bc = pumpdriver.Pump()
    pump_bc.setPump(pump_control_pin= 9, pump_speed= 1, pump_time= 20)
    pump_bc.runPump()
    time.sleep(10)
    pump_co = pumpdriver.Pump()
    pump_co.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 20)
    pump_co.runPump()
    time.sleep(22)
    print('Cleaning finished...')

def read_ocp(filename,path=folder):
    full_path = path + filename + '.txt'
    ocp_data_full = pd.read_csv(full_path,skiprows=11)
    potential_last_10_mean = ocp_data_full[' Potential/V'].iloc[-10:].mean()
    return potential_last_10_mean
# Use example
# read_ocp('OCP_manual_neutral_ph.txt')


# Adjust and test


#pump_and_weight(3,10)

#x,y = 60,60
#stage_instance.xyMoveto( x, y, move_finish = True) #
#time.sleep(2)

#stage_instance.zMoveto(0.4, move_finish = True)
#stage_instance.zMoveto(7, move_finish = True)
#time.sleep(6)

#pump_and_weight(25,2)
#pump_and_weight(20,9,1)
#pump_and_weight(20,10,1)
#ttot = 2        # s, total time
#dt = 0.1       # s, time increment
#fileName = 'test'
#header = 'OCP'   # header for data file
#ocp = hp.potentiostat.OCP(ttot, dt, fileName, header)
#ocp.run()

 
# NEW CYCLE
def cycle(x,y, t2=0,t3=0,t4=0,t5=0,t8=0, ocp1=None,eis1=None,cv=None,ocp2=None,eis2=None,weights_names=None):
    # Move to position and lower
    stage_instance.xyMoveto( x, y, move_finish = True) #
    time.sleep(8)
    stage_instance.zMoveto(low_pos, move_finish = True)
    time.sleep(8)

    # Mix solutions
    if t2 != 0:
        w2 = pump_and_weight(t2,2)
    else:
        w2 = 0
    if t3 != 0:
        w3 = pump_and_weight(t3,3)
    else:
        w3 = 0
    if t4 != 0:
        w4 = pump_and_weight(t4,4)
    else:
        w4 = 0
    if t5 != 0:
        w5 = pump_and_weight(t5,5)
    else:
        w5 = 0
    if t8 != 0:
        w8 = pump_and_weight(t8,8)
    else:
        w8 = 0
    # Pump to cell
    pump_cell = pumpdriver.Pump()
    pump_cell.setPump(pump_control_pin= 9, pump_speed= 1, pump_time= 25)
    pump_cell.runPump()
    time.sleep(32)

    # OCP
    ttot = 40        # s, total time
    dt = 0.1       # s, time increment
    fileName = "OCP_PH_2"
    header = 'OCP'   # header for data file
    ocp = hp.potentiostat.OCP(ttot, dt, fileName, header)
    ocp.run()
    time.sleep(3)
    #EIS1
    # Experimental parameters:
    Eini = read_ocp("OCP_PH_2")     # V, initial potential
    low_freq = 10      # V, first vertex potential
    high_freq = 10000     # V, second vertex potential
    amplitude = 0.05   # V, final potential
    sens = 1e-6      # V/s, scan rate
    qt = 2     # V, potential increment
    fileName = "EIS_PH_2"# base file name for data file
    header = 'EIS'   # header for data file
    # Initialize experiment:
    eis = hp.potentiostat.EIS(Eini=Eini, low_freq=low_freq, high_freq=high_freq, amplitude=amplitude, 
                  sens=1e-6, fileName=fileName, header='EIS')
    # Run experiment:
    eis.run()
    time.sleep(3)
    
    #CV
    #Run CV
    Eini = -0.5     # V, initial potential
    Ev1 = 1.6     # V, first vertex potential
    Ev2 = -0.5    # V, second vertex potential
    Efin = -0.6    # V, final potential
    sr = 0.05      # V/s, scan rate
    dE = 0.005      # V, potential increment
    nSweeps = 2     # number of sweeps
    sens = 1e-4    # A/V, current sensitivity
    
    fileName = cv # base file name for data file
    header = 'CV'   # header for data file
        # Initialize experiment:
    cv = hp.potentiostat.CV(Eini, Ev1,Ev2, Efin, sr, dE, nSweeps, sens, fileName, header)
        # Run experiment:
    cv.run()
    time.sleep(2)
    
    # OCP2
    ttot = 40        # s, total time
    dt = 0.1       # s, time increment
    fileName = ocp2
    header = 'OCP'   # header for data file
    ocp = hp.potentiostat.OCP(ttot, dt, fileName, header)
    ocp.run()
    time.sleep(3)
    #EIS1
    # Experimental parameters:
    Eini = read_ocp(ocp2)     # V, initial potential
    low_freq = 10      # V, first vertex potential
    high_freq = 10000     # V, second vertex potential
    amplitude = 0.05   # V, final potential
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

    pump_remove = pumpdriver.Pump()
    pump_remove.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 30)
    pump_remove.runPump()
    time.sleep(32)
    
    #Clean
    clean(water_pump_pin=8)
    
    time.sleep(2)
    stage_instance.zMoveto(5, move_finish = True)
    time.sleep(5)
    weights_arr = (w2,w3,w4,w5,w8)
    np.save(folder + weights_names, weights_arr)
    return (w2,w3,w4,w5,w8)




series = np.array([
      [ 10, 9    , 8 , 7,   6 ,  5,   4,  3,    2, 1, 0], # pump 2 0.05 NaHCO3
      [ 0 , 1    , 2 , 3,   4 ,  5,   6,  7,    8, 9,10], # pump 3 0.05 Na2CO3
      [ 0 , 0    , 0 , 0,   0 ,  0,   0,  0,    0, 0, 0], # pump 4 0.5 NaHCO3
      [ 0 , 0    , 0 , 0,   0 ,  0,   0,  0,    0, 0, 0], # pump 5 0.5 Na2CO3
      [ 0 , 0    , 0 , 0,   0 ,  0,   0,  0,    0, 0, 0], # pump 8 H20

      ])
series = series*3
print(series.shape)
print(series.sum(axis=0))



y_list = np.repeat((40), 11)
print(y_list)
x_list= np.linspace(30,130,11)
print(x_list)
n_exp=11
weights=[]
for i in range(n_exp):
    weights.append(
    cycle(x_list[i],y_list[i],t2=series[0,i],t3=series[1,i],t4=series[2,i],t5=series[3,i],
          t8=series[4,i],ocp1=f'ocp1_{i}',eis1=f'eis1_{i}',cv=f'cv_{i}',ocp2=f'ocp2_{i}',eis2=f'eis2_{i}', weights_names = f"weights_{i}"
          )
    )
weights_arr=np.array(weights)
np.save('weights_exp_0.05NaHCO3_0.05Na2CO3.npy', weights_arr)
np.save('parameters_exp_0.05NaHCO3_0.05Na2CO3.npy', series)


# Series 2
series = np.array([
      [ 0 , 0    , 0 , 0,   0 ,  0,   0,  0,    0, 0, 0], # pump 2 0.05 NaHCO3
      [ 0 , 0    , 0 , 0,   0 ,  0,   0,  0,    0, 0, 0], # pump 3 0.05 Na2CO3
      [ 10*1.3, 9*1.3    , 8*1.3 , 7*1.3,   6*1.3 ,  5*1.3,   4*1.3,  3*1.3,    2*1.3, 1*1.3, 0*1.3], # pump 4 0.5 NaHCO3 SLOW PUMP
      [ 0 , 1    , 2 , 3,   4 ,  5,   6,  7,    8, 9,10], # pump 5 0.5 Na2CO3
      [ 0 , 0    , 0 , 0,   0 ,  0,   0,  0,    0, 0, 0], # pump 8 H20

      ])
series = series*3
print(series.shape)
print(series.sum(axis=0))



y_list = np.repeat((30), 11)
print(y_list)
x_list= np.linspace(25,125,11)
print(x_list)
n_exp=11
weights=[]
for i in range(n_exp):
    weights.append(
    cycle(x_list[i],y_list[i],t2=series[0,i],t3=series[1,i],t4=series[2,i],t5=series[3,i],
          t8=series[4,i],ocp1=f'ocp1_{i}',eis1=f'eis1_{i}',cv=f'cv_{i}',ocp2=f'ocp2_{i}',eis2=f'eis2_{i}', weights_names = f"weights_{i}")
    )
weights_arr=np.array(weights)
np.save('weights_exp_0.5NaHCO3_0.5Na2CO3_s2.npy', weights_arr)
np.save('parameters_exp_0.5NaHCO3_0.5Na2CO3_s2.npy', series)