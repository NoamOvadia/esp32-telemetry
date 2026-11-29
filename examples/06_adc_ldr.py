"""Read raw light measurements

Run on: ESP32 A
Setup: Wire 3V3 -> LDR -> GPIO4 junction -> 10k resistor -> GND. Disconnect USB while wiring.
Expected: Ten raw values, normally higher in brighter light.
Try it: Record separate bright and dark reference readings.
"""

from machine import ADC, Pin
from time import sleep_ms

sensor = ADC(Pin(4), atten=ADC.ATTN_11DB)
for sample in range(10):
    print("Raw ADC:", sensor.read_u16())  # Scaled raw reading, 0..65535.
    sleep_ms(300)
