"""Poll a UDP socket without waiting forever

Run on: ESP32 B
Setup: Run instead of 11; start 12 to send. Match the SSID/password.
Expected: Idle messages until a packet arrives; prints its length.
Try it: Observe what happens when the sender stays silent.
"""

import network
import socket
import select
from time import ticks_ms, ticks_diff

ap = network.WLAN(network.WLAN.IF_AP)
ap.active(True)
ap.config(ssid="LDR-TEAM-01", security=3, key="LabDemo123", max_clients=1)
udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    ip = ap.ipconfig("addr4")[0]
    udp.bind(socket.getaddrinfo(ip, 9001, socket.AF_INET, socket.SOCK_DGRAM)[0][-1])
    print("Receiver IP:", ip)
    poller = select.poll()
    poller.register(udp, select.POLLIN)
    last = ticks_ms()
    while True:
        for event in poller.poll(100):  # Wait at most 100 ms.
            flags = event[1]
            if flags & (select.POLLERR | select.POLLHUP):
                raise OSError("Socket error")
            if flags & select.POLLIN:
                packet, sender = udp.recvfrom(128)
                print("Received:", len(packet), "bytes", sender)
        now = ticks_ms()
        if ticks_diff(now, last) >= 1000:
            print("Main loop still running")
            last = now
finally:
    udp.close()
    ap.active(False)
