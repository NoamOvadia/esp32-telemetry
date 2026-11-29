"""Bitwise AND, OR, XOR, NOT and shifts

Run on: PC or ESP32
Setup: None.
Expected: AND 08, OR 88, XOR 00, NOT F7, SHIFT 03.
Try it: Try a different mask and predict which bits change.
"""

flags = 0b00001000
mask = 0b00001000
print("AND {:02X}".format(flags & mask))  # Keep selected bits.
print("OR {:02X}".format(flags | 0x80))  # Set bit 7.
print("XOR {:02X}".format(flags ^ mask))  # Toggle selected bits.
print("NOT {:02X}".format((~flags) & 0xFF))  # Invert only eight bits.
print("SHIFT {:02X}".format(0b00110000 >> 4))
