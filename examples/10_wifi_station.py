"""Join the local Wi-Fi network

Run on: ESP32 A
Setup: Start example 09 on B. Set the same team SSID/password.
Expected: Sender IP or connection failed.
Try it: Use a wrong lab password, then correct it and retry.
"""

import network
from time import sleep_ms

SSID = "LDR-TEAM-01"
PASSWORD = "LabDemo123"
sta = network.WLAN(network.WLAN.IF_STA)
sta.active(True)
sta.config(reconnects=0)  # Limit this practice attempt.
sta.connect(SSID, PASSWORD)
for attempt in range(20):
    if sta.isconnected():
        break
    sleep_ms(250)
if sta.isconnected():
    print("Sender IP:", sta.ipconfig("addr4")[0])
else:
    print("Wi-Fi not connected")
    sta.active(False)
