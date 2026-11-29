"""Map a practice measurement to a different scale

Run on: PC or ESP32
Setup: None. Example uses a position sensor, not the project LDR.
Expected: Position: 5.0 cm.
Try it: Try a raw value below the reference range; discuss clipping.
"""

low, high, raw = 100, 500, 300
# Normalize a position sensor to a 0..10 cm range.
if high == low:
    print("Invalid reference range")
else:
    fraction = (raw - low) / (high - low)
    print("Position:", 10 * fraction, "cm")
