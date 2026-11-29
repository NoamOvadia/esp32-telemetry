"""Display text and draw a practice progress bar

Run on: ESP32 B
Setup: Run 13 first; install SSD1306 driver as described in README.
Expected: OLED PRACTICE and a partly filled bar.
Try it: Change fill width to 25; try a different text position.
"""

from machine import I2C, Pin
from ssd1306 import SSD1306_I2C

bus = I2C(0, sda=Pin(8), scl=Pin(9), freq=100000)
OLED_ADDR = 0x3C  # Change only if scan and module confirm another address.
screen = SSD1306_I2C(128, 64, bus, addr=OLED_ADDR)
screen.fill(0)  # Clear framebuffer.
screen.text("OLED PRACTICE", 0, 0, 1)
screen.rect(0, 18, 100, 10, 1)
screen.fill_rect(2, 20, 60, 6, 1)
screen.show()  # Transfer the framebuffer to the display.
