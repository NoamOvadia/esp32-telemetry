"""Pack a practice message

Run on: PC or ESP32
Setup: None; practice format is unrelated to the project.
Expected: 12 34 56.
Try it: Change the last byte to 0x57.
"""

# bytes() creates an immutable sequence; each value must be 0..255.
packet = bytes([0x12, 0x34, 0x56])
print(" ".join("{:02X}".format(b) for b in packet))
assert len(packet) == 3
