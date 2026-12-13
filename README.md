# ABB MSC230 speed controller BLE protocol description

![](abb.jpg)

(Home Assistant integration for this device is here: [msc230-hass](https://github.com/Kegetys/msc230-hass))

This is a description of the Bluetooth Low Energy protocol used by the [ABB MSC230 Speed Controller](https://new.abb.com/low-voltage/products/wiringaccessories/speed-controller).

The device has two modes, an 'eco/auto' mode for which the speed is set in the android app and manual mode where the speed is controlled by the physical knob. There is a hourly "calendar" which defines which mode the device is in at a specific time.

By setting the calendar entirely to the 'eco/auto' mode its possible to directly control the speed over bluetooth by changing the eco mode speed settings. It takes a few seconds to write the new settings to the device. Constantly changing the settings could result in wear to the flash/eeprom, though the microcontroller in it at least claims to support wear leveling.

Another strategy would be to change the fan minimum speed setting - this way the physical knob could be still used to override the speed.

The controller appears to be made by Taelek Oy. The "ABBEcoControl" android app looks to be a re-skin of their "ecoControl" app - possibly also other Taelek devices use the same protocol.

[ble_protocol](ble_protocol): Advertising packet and services description.

[mqtt_bridge](mqtt_bridge): Python MQTT bridge example for controlling the device.

[internal_photos](internal_photos): Internal photos of the device.

