
"""
Created on Tue Aug  8 13:38:51 2023
class for control the water pump with Arduino
Sectionauthor: Zhu Zhang <z.zhang@uu.nl>

"""

# # full speed for 5 secondpump is 14mL
# # 0.8 full speed for 5 secondpump is 7mL not so good
# # 0.9 full speed for 5 secondpump is 8.5mL
# # 0.95 full speed for 5 secondpump is 11mL
# # 0.85 full speed for 5 secondpump is 7.5mL

from pyfirmata import Board, util
import time
import threading

mega_layout = {
    'digital': tuple(x for x in range(54)),
    'analog': tuple(x for x in range(16)),
    'pwm': tuple(x for x in range(2, 14)),
    'use_ports': True,
    'disabled': (0, 1, 14, 15)  # Rx, Tx, Crystal
}


class Pump:
    
    arduino_connected = False
    arduino_com_num = 'COM0'
    
    @classmethod
    def connectArduino(cls, comNum='COM5'):
        if not cls.arduino_connected:
            cls.arduino_com_num = comNum
            cls.AdnoBoard = Board(cls.arduino_com_num, mega_layout)
            cls.it = util.Iterator(cls.AdnoBoard)
            cls.it.start()
            cls.arduino_connected = True
            print('Arduino connected through %s' % cls.arduino_com_num)
            print('Initializing the Arduino')
            
    @classmethod
    def closeArduino(cls):
        if cls.arduino_connected:
            cls.AdnoBoard.exit()
           
            cls.arduino_connected = False
            print("Arduino disconnected")
        
    def __init__(self):
        self.initializePump()
        self.thread = None
        print('Initializing the Pump')
    
    def initializePump(self):
        # initialization code specific to the pump instance
        self.pump_pin = 9
        self.pump_speed = 1 
        self.pump_time = 5
    
    def setPump(self, pump_control_pin, pump_speed, pump_time):
        """
        The function to set the pump control parameters
        pump_contrl_pin: pin number to control the pump
        pump_speed: set the pump speed betzeen 0 - 1 but normally should be equal or large than 0.9
        pump_time: runing time for the pump in second
        return 0
        """
        self.pump_pin = pump_control_pin
        self.pump_speed = pump_speed # Start with the pump off
        self.pump_time = pump_time
        # Set up pins
        try:
            self.AdnoBoard.digital[self.pump_pin].mode = 3 # sets the digital pin as PWM (same as pinMode in Arduino)
        except:
            print("pin %s is set to full puwer" %self.pump_pin)
            #☻self.AdnoBoard.digital[self.button_pin].mode = 0 # sets the digital pin as input (same as pinMode in Arduino)
            self.AdnoBoard.digital[self.pump_pin].mode = 1 
            self.pump_speed = 1
        
    def runPump(self):
        """
        The function to run the pump
        
        """
        def run_pump_thread():
            
            self.AdnoBoard.digital[self.pump_pin].write(self.pump_speed) # set pump speed
            print(f"Pump is running at speed: {self.pump_speed}\n") # Print the speed of the pump
            print(f"Pump is running time: {self.pump_time}s\n") # Print the speed of the pump
            time.sleep(self.pump_time) # wait for the aked time seconds
            self.AdnoBoard.digital[self.pump_pin].write(0) # turn off pump
            print("Pump is off\n") # Print the status of the pump
        
        if not self.thread or not self.thread.is_alive():
            self.thread = threading.Thread(target=run_pump_thread)
            self.thread.start()
        else:
            print("Pump %d is already running\n" % self.pump_pin)

    def stopPump(self):
        self.AdnoBoard.digital[self.pump_pin].write(0) # turn off pump
        time.sleep(0.5)
        self.AdnoBoard.digital[self.pump_pin].write(0) # turn off pump