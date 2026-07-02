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
import pandas as pd
import hardpotato as hp
import softpotato as sp
import sys
import CHI_Potentiostat as CHIps
from CHI_Potentiostat_760e import CHIpotentiostat # Correct
model = 'chi760e'
path = 'C:/EricA/chi/chi760e.exe' 
folder ='C:/Users/Administrateur/Desktop/Aleksei/robot20012025/CHI_Data/'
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

low_pos = 1.5

"""
stage_instance.xyMoveto( 20, 20, move_finish = True) #
time.sleep(2)
stage_instance.zMoveto(low_pos, move_finish = True)


tmp = pump_and_weight(30,9)
time.sleep(1)
tmp = pump_and_weight(30,10)

time.sleep(2)
stage_instance.zMoveto(7, move_finish = True)
time.sleep(3)
"""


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
    pump_co.setPump(pump_control_pin= 10, pump_speed= 1, pump_time= 20)
    pump_co.runPump()
    time.sleep(22)
    print('Cleaning finished...')

def read_ocp(filename,path='C:/Users/Administrateur/Desktop/Aleksei/robot20012025/CHI_data/'):
    full_path = path + filename + '.txt'
    ocp_data_full = pd.read_csv(full_path,skiprows=11)
    potential_last_10_mean = ocp_data_full[' Potential/V'].iloc[-10:].mean()
    return potential_last_10_mean
# Use example
# read_ocp('OCP_manual_neutral_ph.txt')


# NEW CYCLE
def cycle(x,y, t2=0,t5=0,t6=0,t7=0,t8=0, ocp1=None,eis1=None,cv=None,ocp2=None,eis2=None):
    # Move to position and lower
    stage_instance.xyMoveto( x, y, move_finish = True) #
    time.sleep(2)
    stage_instance.zMoveto(low_pos, move_finish = True)
    time.sleep(6)

    # Mix solutions
    if t2 != 0:
        w2 = pump_and_weight(t2,2)
    else:
        w2 = 0
    if t5 != 0:
        w5 = pump_and_weight(t5,5)
    else:
        w5 = 0
    if t6 != 0:
        w6 = pump_and_weight(t6,6)
    else:
        w6 = 0
    if t7 != 0:
        w7 = pump_and_weight(t7,7)
    else:
        w7 = 0
    if t8 != 0:
        w8 = pump_and_weight(t8,8)
    else:
        w8 = 0
    # Pump to cell
    pump_cell = pumpdriver.Pump()
    pump_cell.setPump(pump_control_pin= 9, pump_speed= 1, pump_time= 30)
    pump_cell.runPump()
    time.sleep(32)

    # OCP
    ttot = 40        # s, total time
    dt = 0.1       # s, time increment
    fileName = ocp1
    header = 'OCP'   # header for data file
    ocp = hp.potentiostat.OCP(ttot, dt, fileName, header)
    ocp.run()
    time.sleep(3)
    #EIS1
    # Experimental parameters:
    Eini = read_ocp(ocp1)     # V, initial potential
    low_freq = 10      # V, first vertex potential
    high_freq = 10000     # V, second vertex potential
    amplitude = 0.05   # V, final potential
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
    
    #Clean_manual
    tmp = pump_and_weight(30,6)
    time.sleep(1)
    tmp = pump_and_weight(30,9)
    time.sleep(1)
    tmp = pump_and_weight(30,10)
    
    time.sleep(2)
    stage_instance.zMoveto(7, move_finish = True)
    time.sleep(3)
    
    return (w2,w5,w6,w7,w8)



import numpy as np

series_1 = np.array([
      [ 0, 0    , 0 , 5.2 , 52,  0,      0,  0,    0,  0], # pump 2 pH 2
      [ 0, 5.6  , 56, 0   , 0 ,  0,      0,  0,    0, 0], # pump 5 pH 4
      [48, 43.2 , 0 , 43.2, 0 , 48,   43.2,  0, 43.2, 0], # pump 6 H2O (50mM NaCl)
      [ 0, 0    , 0 ,    0, 0,   0,    5.2, 52,    0, 0], # pump 7 pH 10
      [ 0, 0    , 0 ,    0, 0,   0,      0,  0,  4.5, 45], # pump 8 pH 12

      ])
series_1 = series_1/1.5
print(series_1.shape)
print(series_1.sum(axis=0))



y_list = np.repeat((30), 10)
print(y_list)
x_list= np.linspace(30,120,10)
print(x_list)
n_exp=10
weights=[]
for i in range(n_exp):
    weights.append(
    cycle(x_list[i],y_list[i],t2=series_1[0,i],t5=series_1[1,i],t6=series_1[2,i],t7=series_1[3,i],t8=series_1[4,i],ocp1=f'ocp1_{i}',eis1=f'eis1_{i}',cv=f'cv_{i}',ocp2=f'ocp2_{i}',eis2=f'eis2_{i}')
    )
weights_arr=np.array(weights)
np.save('weights_exp_50mMNaClpH2_12.npy', weights_arr)
np.save('parameters_exp_50mMNaClpH2_12.npy', series_1)




series_2 = np.array([
      [ 0, 0    , 0 , 5.2 , 52,  0,      0,  0,    0,  0], # pump 2 pH 2
      [ 0, 5.6  , 56, 0   , 0 ,  0,      0,  0,    0, 0], # pump 5 pH 4
      [48, 43.2 , 0 , 43.2, 0 , 48,   43.2,  0, 43.2, 0], # pump 6 H2O (50mM NaCl)
      [ 0, 0    , 0 ,    0, 0,   0,    5.2, 52,    0, 0], # pump 7 pH 10
      [ 0, 0    , 0 ,    0, 0,   0,      0,  0,  4.5, 45], # pump 8 pH 12

      ])
series_2 = series_2/1.5
print(series_2.shape)
print(series_2.sum(axis=0))



y_list = np.repeat((40), 10)
print(y_list)
x_list= np.linspace(30,120,10)
print(x_list)
n_exp=10
weights2=[]
for i in range(n_exp):
    weights2.append(
    cycle(x_list[i],y_list[i],t2=series_2[0,i],t5=series_2[1,i],t6=series_2[2,i],t7=series_2[3,i],t8=series_2[4,i],ocp1=f'ocp1_s2_{i}',eis1=f'eis1_s2_{i}',cv=f'cv_s2_{i}',ocp2=f'ocp2_s2_{i}',eis2=f'eis2_s2_{i}')
    )
weights_arr2=np.array(weights2)
np.save('weights_exp_50mMNaClpH2_12_s2.npy', weights_arr2)
np.save('parameters_exp_50mMNaClpH2_12_s2.npy', series_2)


# Series with 500mM NaCl
series_3 = np.array([
      [ 0, 0    , 0 , 5.2 , 52,  0,      0,  0,    0,  0], # pump 2 pH 2
      [ 0, 5.6  , 56, 0   , 0 ,  0,      0,  0,    0, 0], # pump 5 pH 4
      [48, 43.2 , 0 , 43.2, 0 , 48,   43.2,  0, 43.2, 0], # pump 6 H2O (50mM NaCl)
      [ 0, 0    , 0 ,    0, 0,   0,    5.2, 52,    0, 0], # pump 7 pH 10
      [ 0, 0    , 0 ,    0, 0,   0,      0,  0,  4.5, 45], # pump 8 pH 12

      ])
series_3 = series_3/1.5
print(series_3.shape)
print(series_3.sum(axis=0))



y_list = np.repeat((50), 10)
print(y_list)
x_list= np.linspace(30,120,10)
print(x_list)
n_exp=10
weights3=[]
for i in range(n_exp):
    weights3.append(
    cycle(x_list[i],y_list[i],t2=series_3[0,i],t5=series_3[1,i],t6=series_3[2,i],t7=series_3[3,i],t8=series_3[4,i],ocp1=f'ocp1_s3_{i}',eis1=f'eis1_s3_{i}',cv=f'cv_s3_{i}',ocp2=f'ocp2_s3_{i}',eis2=f'eis2_s3_{i}')
    )
weights_arr3=np.array(weights3)
np.save('weights_exp_500mMNaClpH2_12_s3.npy', weights_arr3)
np.save('parameters_exp_500mMNaClpH2_12_s3.npy', series_3)



# Series with 500mM NaCl
series_4 = np.array([
      [ 0, 0    , 0 , 5.2 , 52,  0,      0,  0,    0,  0], # pump 2 pH 2
      [ 0, 5.6  , 56, 0   , 0 ,  0,      0,  0,    0, 0], # pump 5 pH 4
      [48, 43.2 , 0 , 43.2, 0 , 48,   43.2,  0, 43.2, 0], # pump 6 H2O (50mM NaCl)
      [ 0, 0    , 0 ,    0, 0,   0,    5.2, 52,    0, 0], # pump 7 pH 10
      [ 0, 0    , 0 ,    0, 0,   0,      0,  0,  4.5, 45], # pump 8 pH 12

      ])
series_4 = series_4/1.5
print(series_4.shape)
print(series_4.sum(axis=0))



y_list = np.repeat((70), 10)
print(y_list)
x_list= np.linspace(30,120,10)
print(x_list)
n_exp=10
weights4=[]
for i in range(n_exp):
    weights4.append(
    cycle(x_list[i],y_list[i],t2=series_4[0,i],t5=series_4[1,i],t6=series_4[2,i],t7=series_4[3,i],t8=series_4[4,i],ocp1=f'ocp1_s4_{i}',eis1=f'eis1_s4_{i}',cv=f'cv_s4_{i}',ocp2=f'ocp2_s4_{i}',eis2=f'eis2_s4_{i}')
    )
weights_arr4=np.array(weights4)
np.save('weights_exp_500mMNaClpH2_12_s4.npy', weights_arr4)
np.save('parameters_exp_500mMNaClpH2_12_s4.npy', series_4)




## LEGACY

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
series_1 = series_1*0.8
print(series_1.shape)
print(series_1.sum(axis=0))



x_list = np.repeat((30), 10)
print(x_list)
y_list= np.linspace(30,120,10)
print(y_list)
n_exp=10
weights=[]
for i in range(n_exp):
    weights.append(
    cycle(x_list[i],y_list[i],t1=series_1[0,i],t2=series_1[1,i],t3=series_1[2,i],t4=series_1[3,i],t5=series_1[4,i],t6=series_1[5,i],t7=series_1[6,i],ocp=f'ocp_{i}',eis1=f'eis1_{i}',cv=f'cv_{i}',eis2=f'eis2_{i}')
    )
weights_arr=np.array(weights)
np.save('weights/exp1.npy', weights_arr)
np.save('params/exp1.npy', series_1)