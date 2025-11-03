import asyncio
import sys

import msc230

# bluetooth address of device
bleAddress = sys.argv[1]

print("To confirm pairing turn the knob all the way to the left.")
print("If the pairing fails with Bleak do it manually with bluetoothctl first.")

# get beacon
state = asyncio.run(msc230.getBeacon(bleAddress))
print("beacon: " + str(state))

# get settings
state = asyncio.run(msc230.getSpeed(bleAddress))
print("settings: " + str(state))