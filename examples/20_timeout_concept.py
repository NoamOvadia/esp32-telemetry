"""Recognize stale events in a simulated clock

Run on: PC or ESP32
Setup: None; time is simulated in seconds.
Expected: At 0 and 1: fresh; at 4: stale; at 5: fresh.
Try it: Add an invalid event and decide whether it should refresh time.
"""

last_event = 0
for now, valid_event in ((0, True), (1, False), (4, False), (5, True)):
    if valid_event:
        last_event = now
    print(now, "stale" if now - last_event >= 4 else "fresh")
# This uses a simulated clock. Use ticks_diff for real MicroPython timers.
