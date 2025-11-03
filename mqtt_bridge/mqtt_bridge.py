# example mqtt bridge for ABB MSC230 bluetooth speed controller
# requires Bleak library and paho mqtt client
# on first connect pairing is required by turning the the knob to the left
# if it doesn't work with Bleak use bluetoothctl manually to pair
#
# fills data for homeassistant autodiscovery of a fan device
#
# by Keijo 'Kegetys' Ruotsalainen, www.kegetys.fi

import time
import subprocess
import os
import time
import asyncio

import paho.mqtt.client as mqtt
import os

# bluetooth address of device
bleAddress = "11:22:33:44:55:66"

# mqtt server
mqttServer = "127.0.0.1"
mqttPort = 1883

import msc230

mqttTopic = "homeassistant/fan/msc230"
mqttConfig = mqttTopic + "/config"
mqttOnline = mqttTopic + "/availability"
mqttCommand = mqttTopic + "/command" # not used, but required by HA
mqttState = mqttTopic + "/state" # not used, but required by HA
mqttPercentageCommand = mqttTopic + "/percentage_command"
mqttPercentageState = mqttTopic + "/percentage_state"
mqttModeCommand = mqttTopic + "/mode_command"
mqttModeState = mqttTopic + "/mode_state"

wantedSpeed = 50
wantedAuto = True

def mqttWrite(topic, retain, status):
  client.publish(topic, status, qos=1, retain=retain)

def onConnect(client, userdata, flags, rc):
  if rc == 0:
    print("Connected to broker")
    
    client.subscribe(mqttPercentageCommand)
    client.subscribe(mqttModeCommand)
    
    # write autodiscovery config
    mqttWrite(mqttConfig, True, '{\
      "name": "msc230",\
      "device_class": "fan",\
      "platform": "fan",\
      "unique_id": "msc230",\
      "availability_topic": "'+mqttOnline+'",\
      "payload_available": "online",\
      "payload_not_available": "offline",\
      "command_topic": "'+mqttCommand+'",\
      "state_topic": "'+mqttState+'",\
      "percentage_command_topic": "'+mqttPercentageCommand+'",\
      "percentage_state_topic": "'+mqttPercentageState+'",\
      "preset_modes": ["Auto", "Manual"],\
      "preset_mode_command_topic": "'+mqttModeCommand+'",\
      "preset_mode_state_topic": "'+mqttModeState+'"\
    }')
  else:
    print("Connection failed")

def onMessage(client, userdata, message):
  global wantedSpeed, wantedAuto
  if message.topic == mqttPercentageCommand:
    wantedSpeed = int(message.payload)
    print("Want speed: %d" % wantedSpeed)
  elif message.topic == mqttModeCommand:
    wantedAuto = message.payload.decode("utf-8") == 'Auto'
    print("Want mode: %s" % wantedAuto)
  else:
    print("Unknown message")

async def updateState(fullState):
  global msc230_state
  # read beacon
  beacon = await msc230.getBeacon(bleAddress)
  if beacon == False:
    msc230_state['online'] = False
    return False
  else:
    # got beacon: speed,auto,serial,name
    msc230_state['online'] = True
    msc230_state['speed'] = beacon[0]
    msc230_state['auto'] = beacon[1]
  if fullState:
    # connect to msc230 and get settings
    state = await msc230.getSpeed(bleAddress)
    if state == False:
      msc230_state['online'] = False
      return False
    else:
      msc230_state['speed_set'] = state[0]
      msc230_state['auto_set'] = state[1]
      return True
  return True

# publish current state to mqtt
def publishState():
  global msc230_state_published
  if msc230_state_published != msc230_state:
    #speed = msc230_state['speed_set'] if msc230_state['auto'] else int(msc230_state['speed'])
    speed = int(msc230_state['speed'])
    print("publish speed", speed)
    mqttWrite(mqttOnline, True, 'online' if msc230_state['online'] else "offline")
    mqttWrite(mqttCommand, True, 'ON')
    mqttWrite(mqttState, True, 'ON' if msc230_state['speed'] > 0 else "OFF")
    mqttWrite(mqttPercentageState, True, speed)
    mqttWrite(mqttModeState, True, 'Auto' if msc230_state['auto_set'] else "Manual")
    msc230_state_published = dict(msc230_state)
    
# connect to MQTT server
client = mqtt.Client()
client.on_connect = onConnect
client.on_message = onMessage
client.will_set(mqttOnline, "offline", 1, retain=True)
client.connect(mqttServer, mqttPort, 60)
client.loop_start()

# current device state
msc230_state = {
  'online': False,
  'speed': 0.0,     # current actual fan speed
  'auto': False,    # auto (controlled by speed_set) or manual mode (controlled by physical knob)
  'speed_set': 40,  # speed in auto mode
  'auto_set': False,# auto/manual mode in settings
}

# device state published to mqtt
msc230_state_published = dict(msc230_state)

async def main():  
  global wantedSpeed
  global wantedAuto
  global msc230_state
  
  # initially connect to device and get its beacon & settings
  while not await updateState(True):
    print("Connect to device failed...")
    publishState()
    time.sleep(3)
  print("Got initial state: ", msc230_state)
  wantedSpeed = msc230_state['speed_set']
  wantedAuto = msc230_state['auto_set']
  publishState()

  # loop waiting for new settings & read beacon
  try:
    fails = 0
    while True:
      time.sleep(3)
      # read beacon only
      if await updateState(False):
        publishState()
        fails = 0
      else:
        fails = fails + 1
        print("No beacon (%d)" % fails)

      # apply request
      if wantedSpeed != msc230_state['speed_set'] or wantedAuto != msc230_state['auto_set']:
        state = await msc230.setSpeed(bleAddress, wantedSpeed, wantedAuto)
        if state == False:
          fails = fails + 1
          print("Set state failed (%d)" % fails)
        else:
          # successfully set new state
          msc230_state['online'] = True
          msc230_state['speed_set'] = state[0]
          msc230_state['auto_set'] = state[1]
          # publish new state only if it still matches wanted speed (user could have asked another speed meanwhile)
          if wantedSpeed == state[0] and wantedAuto == state[1]:
            publishState()
          fails = 0
          
      if fails > 5:
        print("Device offline?")
        msc230_state['online'] = False
        publishState()
        time.sleep(10)

  except KeyboardInterrupt:
    print("exiting")
    mqttWrite(mqttOnline, True, 'offline')
    client.disconnect()
    client.loop_stop()

asyncio.run(main())
