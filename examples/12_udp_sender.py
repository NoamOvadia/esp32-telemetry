"""Send a three-byte UDP practice message

Run on: ESP32 A
Setup: Start 11 on B; copy its printed IP and match SSID/password.
Expected: Sent: 3 bytes; check receiver console to confirm arrival.
Try it: Change the last byte, then try mismatched ports and explain the result.
"""

import network
import socket
from time import sleep_ms

SSID = "LDR-TEAM-01"
PASSWORD = "LabDemo123"
RECEIVER_IP = "192.168.4.1"  # Replace with B's actual printed IP.
PORT = 9001
sta = network.WLAN(network.WLAN.IF_STA)
sta.active(True)
sta.config(reconnects=0)
if not sta.isconnected():
    sta.connect(SSID, PASSWORD)
for attempt in range(20):
    if sta.isconnected():
        break
    sleep_ms(250)
if not sta.isconnected():
    sta.active(False)
    raise RuntimeError("Wi-Fi not connected")
address = socket.getaddrinfo(RECEIVER_IP, PORT, socket.AF_INET, socket.SOCK_DGRAM)[0][-1]
udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    print("Sent:", udp.sendto(bytes([0x12, 0x34, 0x56]), address), "bytes")
finally:
    udp.close()
# Sending successfully does not prove delivery; verify B's console.
