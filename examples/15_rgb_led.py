"""Test built-in addressable RGB LED

Run on: ESP32 A or B
Setup: Verify actual board pin: DevKitC-1 v1.0 GPIO48; v1.1 GPIO38.
Expected: Weak green, strong green, orange, red, off.
Try it: Change brightness without changing hue.
"""

from machine import Pin
from neopixel import NeoPixel
from time import sleep_ms

LED_PIN = 48  # Change to match your board revision.
led = NeoPixel(Pin(LED_PIN), 1)
try:
    for color in ((0, 16, 0), (0, 120, 0), (90, 30, 0), (90, 0, 0)):
        led[0] = color  # RGB channels, each 0..255.
        led.write()
        sleep_ms(500)  # Blocking delay for this isolated color test only.
finally:
    led[0] = (0, 0, 0)
    led.write()
