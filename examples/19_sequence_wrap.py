"""Understand an eight-bit wrapping counter

Run on: PC or ESP32
Setup: None.
Expected: 254, 255, 0, 1.
Try it: Explain why wrapping is necessary in a one-byte field.
"""

value = 254
for _ in range(4):
    print(value)
    value = (value + 1) % 256  # Practice counter, not a send loop.
