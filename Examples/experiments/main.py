

import sys
import os
import time 
import numpy as np
import pandas as pd
import json 
import matplotlib.pyplot as plt


parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(parent_dir)

# Import file from folders to control the devices

from source.source_voltmeter import Driver_keithley as sv
from source.spectrometer import spectrometer_driver as sd
from source.step_by_step_motor import motor_drive as md



motor_port = "COM14" # Port for Arduino connected to step motor
motor = md.connect_to_arduino(motor_port) # Create the connection

thermometers_port = "COM13" # Port for thermometers
thermometers = td.connect_to_arduino(thermometers_port) # Create the connection

voltmeter_address = 'GPIB0::22::INSTR' # Voltmeter GPIB address
source_address = 'GPIB0::16::INSTR' # Source GPIB address

source, voltmeter = sv.connect_intruments(source_address, voltmeter_address) # create separated instrument objects

#----------------------------------------------------------------------------

# Define  initial, final and current step un Amperes
initialC = 0.0 
finalC = 2.4e-2
setpC = 2.4e-3

currents = np.arange(initialC, finalC, setpC) # numerical array with all current value
currents1 = np.linspace(initialC, finalC, 3)
delay = 1

tiempo = time.time() # Obtiene el tiempo actual

md.send_movement_command(motor, "1000") # Get up the system
md.wait_for_movement_to_complete(motor)
#----------------------------------------------------------------------------

# Loop to do the experimental measures at each step
for i in currents1:
    level = i # Incrementa el nivel del source
    md.send_movement_command(motor, "-25")
    md.wait_for_movement_to_complete(motor)  # Ensure movement is completed

    time.sleep(1)

    sv.program_source(source, voltmeter, level, delay, tiempo) # Programa y mide

    time.sleep(1)

    temp1, temp2 = td.query_temperatures(thermometers)
    print(f"Temperature 1: {temp1} °C, Temperature 2: {temp2} °C")

    time.sleep(1)

for i in currents1:
    level = i # Incrementa el nivel del source
    md.send_movement_command(motor, "25")
    md.wait_for_movement_to_complete(motor)  # Ensure movement is completed

    time.sleep(1)

    sv.program_source(source, voltmeter, level, delay, tiempo) # Programa y mide

    time.sleep(1)

    temp1, temp2 = td.query_temperatures(thermometers)
    print(f"Temperature 1: {temp1} °C, Temperature 2: {temp2} °C")

    time.sleep(1)

#----------------------------------------------------------------------------

# Finish the protocol

sv.program_source(source, voltmeter, 0.0, delay,tiempo) # set source at 0.0 amperes

md.send_movement_command(motor, "1000") # Get up the system

# close all connections
md.close_connection(motor)
td.close_connection(thermometers)
sv.close_instruments(source, voltmeter)

