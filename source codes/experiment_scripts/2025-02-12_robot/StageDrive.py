# -*- coding: utf-8 -*-
"""
Created on Wed Aug 16 13:39:00 2023
class for control the ender-2 pro stage 
Sectionauthor: Zhu Zhang <z.zhang@uu.nl>
"""

import serial
import time


class StageControl:
    
    stage_connected = False
    stage_com_num = 'COM8'
    stage_serial = None
    
        
    @classmethod
    def connectStage(cls, comNum='COM8'):
        """
        The function to set connect the stage to the PC
        comNum: COM number of the stage 
        return 0
        """
        if not cls.stage_connected:
            cls.stage_com_num = comNum
            cls.stage_serial = serial.Serial(cls.stage_com_num, 115200, timeout=1)  # Change baud rate if needed
            cls.stage_connected = True
            print('stage connected through %s' % cls.stage_com_num)
            
            
    @classmethod
    def closeStage(cls):
        if cls.stage_connected:
            cls.stage_serial.close()
            cls.stage_connected = False
            print("stage disconnected")
    
    def __init__(self):
        self.initializeStage()
        
    def initializeStage(self):
        """
        The function to initiqlize the stage
        return 0
        """
        # initialization code specific to the pump instance
        self.feedrate_x = 10 # 10mm/s
        self.feedrate_y = 10
        self.feedrate_z = 10
        self.stepDistance_x = 5 # in mm
        self.stepDistance_y = 5 # 
        self.upHeight_z = 10
        
        self.Z_offset = 0 
        
        
        if self.stage_connected:  # Check if stage is connected
            self.send_gcode('G21') # set units to mm,all positions, offsets, rates, accelerations, etc. 
            print('Initializing the Stage')
            time.sleep(0.5)
            # specified in G-code parameters are intereted as millimeters.
            self.send_gcode('G90') # absolute positioning mode
            time.sleep(0.5)
            self.send_gcode("M107") # turn off the fan
            time.sleep(0.5)
            self.send_gcode("M106 S1")
            time.sleep(0.5)
            
            self.send_gcode(f"G1 Z{self.Z_offset +4} F{self.feedrate_z*60}")
            time.sleep(0.5)
            print('Move the Z to offset', self.Z_offset +4)
        else:
            print("Stage connection not established.")
    def homeStage(self):
        """
        The function to Home the stage head to the home position
        return 0
        """
        self.send_gcode('G28')  # Homing stage to Minimum Position
        time.sleep(1)
        return 0
        
        
    def setStage(self, feedrate_x, feedrate_y, feedrate_z, stepDistance_x, stepDistance_y, upHeight_z):
        
        """
        The function to set the stage control parameters
        feedrate_x: stage move speed in x axis unit in mm/s
        stepDistance_x: move distance for one step movement in x axis unit in mm
        upHeight_z: the electrochemical cell upmove distance after the measurement is done unit in mm
        return 0
        """
        self.feedrate_x = feedrate_x # 10mm/s
        self.feedrate_y = feedrate_y
        self.feedrate_z = feedrate_z
        self.stepDistance_x = stepDistance_x # in mm
        self.stepDistance_y = stepDistance_y 
        self.upHeight_z = upHeight_z
        
    def xyMoveto(self, x_pos, y_pos, move_finish = True):
        
        """
        The function to move the stage to the target position
        x_pos: stage x target positon 
        y_pos: stage y target positon
        move_finish: wait for the move to finish, and then can run the next command, default is True
        return x y target position
        """
        
        self.x_pos = x_pos
        self.y_pos = y_pos
        
        self.send_gcode(f"G1 X{self.x_pos} F{self.feedrate_x*60} Y{self.y_pos} F{self.feedrate_y*60}")
        if move_finish:
            self.send_gcode("M400")
        
        return self.x_pos, self.y_pos
    
    def zMoveto(self, z_pos, move_finish = True):
        
        """
        The function to move the stage in Z axis to the target position
        z_pos: stage z target positon 
        
        move_finish: wait for the move to finish, and then can run the next command, default is True
        return z target position
        """
        
        self.z_pos = z_pos + self.Z_offset
        
        self.send_gcode(f"G1 Z{self.z_pos} F{self.feedrate_z*60}")
        if move_finish:
            self.send_gcode("M400")
        
        return self.z_pos 
    
    # Define a function to send G-code commands
    def send_gcode(self, command):
        """
        The function to send the G code to the stage
        command: G code command
        return 0
        """
        try:
            self.stage_serial.write((command + "\n").encode())
            # Optional: Ensure the command was sent by checking the buffer status
            time.sleep(0.5)
        except serial.SerialException as e:
        print(f"Error sending G-code: {e}")
        
        return None
    
    def query(self, command):
        """
        The function to query the the information from the stage
        command: G code command of querying
        return queried information
        """
        self.stage_serial.write((command + '\n').encode())
        time.sleep(0.1)
        response_lines = []
        while True:
            response = self.stage_serial.readline().decode().strip()
            if response:
                response_lines.append(response)
            else:
                break
        return response_lines
        
        
    def getCurrentPos(self, move_finish = True ):
        """
        The function to get the current head position corrodinate
        return current_position
        """
        if move_finish:
            self.send_gcode("M400")
        time.sleep(0.5)
        current_position = self.query("M114")
        # self.x_pos_now = current_position[0]
        # self.y_pos_now = current_position[1]
        # self.z_pos_now = current_position[2]
        
        return current_position
    
    def checkEEPROM(self, move_finish = True):
        
        """
        The function to get the EEPROM information
        
        return the information
        """
        if move_finish:
            self.send_gcode("M400")
        time.sleep(0.5)
        response = self.query("M504")
       
        return response
    
    def endStop(self, move_finish = True):
        
        """
        The function check if the end stop is on or off 
        return yes or no
        """
        if move_finish:
            self.send_gcode("M400")
        time.sleep(0.5)
        response = self.query("M211")
        
        return response





#%%
import time

# Example usage
if __name__ == "__main__":
    stage_instance = StageControl()
    stage_instance.connectStage()
#%%
    feedrate_x = 100
    feedrate_y = 100
    feedrate_z = 100
    stepDistance_x = 15
    stepDistance_y = 15
    upHeight_z = 10
    x_pos = 50
    y_pos = 50
    z_pos = 10
    
    points_x = 10
    points_y = 10
    
    try:
        stage_instance.setStage(feedrate_x, feedrate_y, feedrate_z, stepDistance_x, stepDistance_y, upHeight_z)
        
        stage_instance.xyMoveto( x_pos, y_pos, move_finish = True)
        time.sleep(5)  # waiting for the stage finish
        stage_instance.zMoveto(z_pos, move_finish = True)
    except KeyboardInterrupt:
        
        stage_instance.closeStage()

