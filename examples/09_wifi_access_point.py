"""Create a local Wi-Fi access point

Run on: ESP32 B
Setup: Choose a unique team SSID and matching lab-only password in examples 09–12.
Expected: Receiver IP printed; AP remains active until reset/deactivated.
Try it: Connect the other ESP32 using example 10.
"""

import network
from time import sleep_ms

SSID = "LDR-TEAM-01"  # Change for each team.
PASSWORD = "LabDemo123"  # Example only; never use personal credentials.
ap = network.WLAN(network.WLAN.IF_AP)
ap.active(True)
ap.config(ssid=SSID, security=3, key=PASSWORD, max_clients=1)
print("Receiver IP:", ap.ipconfig("addr4")[0])
try:
    while True:
        print("Station connected:", ap.isconnected())
        sleep_ms(1000)
finally:
    ap.active(False)
