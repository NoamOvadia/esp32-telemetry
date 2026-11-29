"""Use a wrap-safe nonblocking timer

Run on: ESP32 A or B
Setup: None.
Expected: Three periodic Tick messages with work continuing between them.
Try it: Change the period and compare with a long blocking sleep.
"""

from time import ticks_ms, ticks_diff, sleep_ms

last = ticks_ms()
count = 0
while count < 3:
    now = ticks_ms()
    if ticks_diff(now, last) >= 500:
        print("Tick", count + 1)
        count += 1
        last = now
    # Other work could run here on every pass.
    sleep_ms(10)
