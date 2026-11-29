"""Validate a practice packet

Run on: PC or ESP32
Setup: None. Format: marker 0xD2 and speed 0..80.
Expected: True, False, False, False.
Try it: Add a test for an empty message.
"""

def valid(packet):
    # Length must be checked before accessing any byte.
    return len(packet) == 2 and packet[0] == 0xD2 and packet[1] <= 80

for packet in (b"\xD2\x28", b"\xD2", b"\xD3\x28", b"\xD2\x51"):
    print(valid(packet))
