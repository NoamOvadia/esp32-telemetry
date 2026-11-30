"""Send a three-byte UDP practice message once a second until Ctrl+C.

Run on: ESP32 A
Setup: Start 11 on B; copy its printed IP and match SSID/password.
Expected: 12 34 00, 12 34 01, and so on through 12 34 FF before wrapping.
Try it: Compare the printed sequence with the last byte on the receiver.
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
seq = 0
try:
    while True:
        packet = bytes([0x12, 0x34, seq])
        sent = udp.sendto(packet, address)
        print("Sent:", sent, "bytes | SEQ:", seq)
        seq = (seq + 1) % 256
        sleep_ms(1000)
except KeyboardInterrupt:
    print("Stopped")
finally:
    udp.close()
# Sending successfully does not prove delivery; verify B's console.
