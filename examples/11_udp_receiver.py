"""Receive UDP practice messages and show activity on the RGB LED."""
import network
import select
import socket
from machine import Pin
from neopixel import NeoPixel
from time import ticks_diff, ticks_ms

SSID = "LDR-TEAM-01"
PASSWORD = "LabDemo123"
PORT = 9001
LED_PIN = 48  # Use 38 if your board wires the RGB LED to GPIO 38.
FLASH_MS = 60
IDLE_MS = 3000
POLL_MS = 20
GREEN = (0, 125, 0)
ORANGE = (90, 30, 0)
OFF = (0, 0, 0)

led = NeoPixel(Pin(LED_PIN), 1)

def set_led(color):
    led[0] = color
    led.write()

ap = network.WLAN(network.WLAN.IF_AP)
udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    ap.active(True)
    ap.config(ssid=SSID, security=3, key=PASSWORD, max_clients=1)
    ip = ap.ipconfig("addr4")[0]
    address = socket.getaddrinfo(ip, PORT, socket.AF_INET, socket.SOCK_DGRAM)[0][-1]
    udp.bind(address)
    poller = select.poll()
    poller.register(udp, select.POLLIN)
    print("Receiver IP:", ip)

    set_led(ORANGE)
    last_packet = None
    while True:
        for event in poller.poll(POLL_MS):
            flags = event[1]
            if flags & (select.POLLERR | select.POLLHUP):
                raise OSError("UDP socket error")
            if flags & select.POLLIN:
                packet, sender = udp.recvfrom(128)
                set_led(GREEN)
                last_packet = ticks_ms()
                hex_data = " ".join("{:02X}".format(b) for b in packet)
                print("Received from:", sender, "| Hex:", hex_data)
                if len(packet) == 3:
                    print("SEQ:", packet[2])
                else:
                    print("SEQ unavailable: expected 3 bytes")

        if last_packet is not None:
            elapsed = ticks_diff(ticks_ms(), last_packet)
            if elapsed >= IDLE_MS:
                set_led(ORANGE)
                last_packet = None
            elif elapsed >= FLASH_MS and led[0] != OFF:
                set_led(OFF)
except KeyboardInterrupt:
    print("Stopped")
finally:
    udp.close()
    ap.active(False)
    set_led(OFF)
