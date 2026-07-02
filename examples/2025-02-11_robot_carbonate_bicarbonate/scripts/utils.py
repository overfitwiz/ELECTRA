# -*- coding: utf-8 -*-
"""
Created on Mon Feb 12 13:15:20 2024

@author: Administrateur
"""
import time 
import PumpDriver as pumpdriver
pumpdriver.Pump.connectArduino(comNum='COM5')

def clean():
    try:
        pumpdriver.Pump.connectArduino(comNum='COM5')
    except:
        print("Pump connection failed")
    pump_3 = pumpdriver.Pump()
    pump_3.setPump(pump_control_pin= 4, pump_speed= 1, pump_time= 20)
    
    pump_4 = pumpdriver.Pump()
    pump_4.setPump(pump_control_pin= 5, pump_speed= 1, pump_time= 20)
    
    pump_4.runPump()
    time.sleep(5)
    pump_3.runPump()
    time.sleep(5)
    pump_4.runPump()
