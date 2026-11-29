"""Find the OLED I2C address

Run on: ESP32 B
Setup: OLED VCC=3V3, GND=GND, SDA=GPIO8, SCL=GPIO9; wire with USB disconnected.
Expected: Usually ['0x3c'] or ['0x3d'].
Try it: Check wiring if the list is empty.
"""

from machine import I2C, Pin
bus = I2C(0, sda=Pin(8), scl=Pin(9), freq=100000)
print([hex(address) for address in bus.scan()])
