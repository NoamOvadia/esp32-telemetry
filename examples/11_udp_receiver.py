"""Receive a three-byte UDP practice message

Run on: ESP32 B
Setup: Stop example 09 first. Set unique SSID/password matching 12.
Expected: Length: 3 bytes | Hex: 12 34 56.
Try it: Send a different practice packet; inspect its source port.
"""

import network
import socket

SSID = "LDR-TEAM-01"
PASSWORD = "LabDemo123"
PORT = 9001  # Practice only; project uses 9000.
ap = network.WLAN(network.WLAN.IF_AP)
ap.active(True)
ap.config(ssid=SSID, security=3, key=PASSWORD, max_clients=1)
ip = ap.ipconfig("addr4")[0]
address = socket.getaddrinfo(ip, PORT, socket.AF_INET, socket.SOCK_DGRAM)[0][-1]
udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    udp.bind(address)  # Listen on the local IP and port.
    print("Receiver IP:", ip)
    while True:
        packet, sender = udp.recvfrom(128)  # Wait for one datagram.
        print("Received from:", sender)
        print("Length:", len(packet), "bytes | Hex:",
              " ".join("{:02X}".format(b) for b in packet))
finally:
    udp.close()
    ap.active(False)
