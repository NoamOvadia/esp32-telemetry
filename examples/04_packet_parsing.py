"""Extract a practice bit field

Run on: PC or ESP32
Setup: None. Practice format: marker 0xC3, then flags.
Expected: Mode: 3; alarm: True.
Try it: Predict results when the flags byte changes to 0x20.
"""

packet = bytes([0xC3, 0b10110000])
# Bits 5:4 hold a mode; bit 7 holds a practice alarm.
if len(packet) == 2 and packet[0] == 0xC3:
    flags = packet[1]
    print("Mode:", (flags >> 4) & 0b11)
    print("Alarm:", bool(flags & 0b10000000))
else:
    print("Invalid practice packet")
