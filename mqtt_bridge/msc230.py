# example code for connecting to ABB MSC230 bluetooth speed controller
# requires Bleak library
# on first connect pairing is required by turning the the knob to the left
# if it doesn't work with Bleak use bluetoothctl manually to pair
#
# by Keijo 'Kegetys' Ruotsalainen, www.kegetys.fi

import asyncio
import time
from bleak import BleakClient
from bleak import BleakScanner
from bleak.exc import BleakError
from struct import *

register_settings = "2be32db1-5f6b-5bd8-8238-d6dfb1649000"
register_save = "2be32db1-5f6b-5bd8-8a38-d6dfb1649000"

def hex(data):
  return "".join("%02x" % b for b in data)
  
# change settings for user program speed and user mode
# address = bluetooth address "11:22:33:44:55:66"
# speed = 0 to 100
# auto = True: controlled by set value, False: controlled by physical knob manually
async def setSpeed(address, speed, auto):
  print("setSpeed: ", end='', flush=True)
  try:
    speed = max(0, min(speed, 100))
    async with BleakClient(address, timeout=5) as client:
      print("C", end='', flush=True)
      pairResults = await client.pair()
      print("P", end='', flush=True)
      
      # read current state, change it, write new
      print("R", end='', flush=True)
      data = await client.read_gatt_char(register_settings)
      data[0] = speed # speed between 0 and 100 (0x64)
      if auto:
        data[15] = 0x02 # auto mode
      else:
        data[15] = 0x01 # manual mode
      print("W", end='', flush=True)
      await client.write_gatt_char(register_settings, data)
      
      # apply settings
      print("A", end='', flush=True)
      await client.write_gatt_char(register_save, bytes([0x83]))  
      print(" done", flush=True)
    return speed, auto
  except Exception as e:
    print('Exception at setSpeed:', e)
    return False
    
# get settings for user program speed and user mode
# address = bluetooth address "11:22:33:44:55:66"
# returns speed,auto
async def getSpeed(address):
  print("getSpeed: ", end='', flush=True)
  try:
    async with BleakClient(address, timeout=10) as client:
      print("C", end='', flush=True)
      pairResults = await client.pair()
      print("P", end='', flush=True)
      
      # get state
      print("R", end='', flush=True)
      data = await client.read_gatt_char(register_settings)
      #print(hex(data))
      speed = max(0, min(int(data[0]), 100))
      auto = data[15] == 0x02
      print(" done", flush=True)
      return speed, auto
  except Exception as e:
    print('Exception at getSpeed:', e)
    return False

# parse beacon data
async def getBeacon(address):
  try:
     tempdevice = await BleakScanner.find_device_by_address(address, timeout=10)
     adv = tempdevice.details['props']['ManufacturerData'][1162]
     # speed is 10x
     # flags 0x40 = eco+auto, 0x10 = com
     # unknown = maybe version?
     # serial = serial number
     # name = device name
     speed,flags,unknown,serial,name = unpack('<HBBI10s', adv)
     speed = float(speed) / 10.0
     auto = flags == 0x40
     return [speed, auto, serial, name]
  except Exception as e:
    print('Exception at getBeacon:', e)
    return False
