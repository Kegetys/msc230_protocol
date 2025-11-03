## Python MQTT bridge example for ABB MSC230 Fan Controller

Install bleak & paho:
```
pip install paho-mqtt
pip install bleak
```

Find the bluetooth address of the device ie. with `hcitool lescan`, it should have name 'Tael'.

Run test.py with the address:
`python3 test.py 11:22:33:44:55:66`

The script should read the beacon data and then try to connect to the device to retrieve the user speed setting. The connection requires pairing by turning the knob to the left when the LED starts blinking. If the pairing with the script fails use ie. bluetoothctl to pair to the device (`pair 11:22:33:44:55:66`, `disconnect 11:22:33:44:55:66`).

Using the official ABBEcoControl phone app fill the entire schedule with the 'eco' mode setting.

Put the address and MQTT server IP in mqtt_bridge.py and run it.

If you have Home Assistant running in the same MQTT server it should auto discover the new 'msc230' fan. Or control it manually with MQTT:

`homeassistant/fan/msc230/mode_command -> "Auto"`

`homeassistant/fan/msc230/percentage_command -> Speed between 0 and 100`

