"""Understand FIFO and median separately

Run on: PC or ESP32
Setup: None. Practice uses five temperature readings.
Expected: Median 22; original list unchanged; FIFO removes 24.
Try it: Try another five-value list and explain why sorting in place is risky.
"""

readings = [24, 21, 90, 22, 20]
ordered = sorted(readings)  # New list, original arrival order is preserved.
print("Median:", ordered[2])
print("Arrival order:", readings)
oldest = readings.pop(0)
readings.append(23)
print("Removed:", oldest, "Queue:", readings)
