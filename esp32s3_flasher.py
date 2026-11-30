import sys
import subprocess
from pathlib import Path
from serial.tools import list_ports

# Configuration
FIRMWARE_FOLDER = "./firmwares"
BAUD = "460800"


def detect_esp32():
    for port in list_ports.comports():
        description = (port.description or "").lower()

        if any(name in description for name in [
            "cp210", "ch340", "ch910",
            "usb serial", "usb jtag", "espressif"
        ]):
            return port.device

    return None


def run_esptool(port, *args):
    command = [
        sys.executable, "-u", "-m", "esptool",
        "--chip", "esp32s3",
        "--port", port,
        "--baud", BAUD,
        *args
    ]

    subprocess.run(command, check=True)


def main():
    folder = Path(FIRMWARE_FOLDER)
    files = list(folder.glob("*.bin"))

    if len(files) != 1:
        print(f"[ERROR] Expected one BIN file, found {len(files)}")
        return

    firmware = files[0].resolve()
    port = detect_esp32()

    if not port:
        print("[ERROR] ESP32 not found")
        return

    print(f"[ESP32] Port: {port}", flush=True)
    print(f"[FILE] Firmware: {firmware.name}", flush=True)

    try:
        # Step 1: Erase entire flash
        print("\n[1/2] Erasing entire flash...\n", flush=True)
        run_esptool(port, "erase-flash")

        # Step 2: Flash new firmware
        print("\n[2/2] Flashing firmware...\n", flush=True)
        run_esptool(
            port,
            "--after", "hard-reset",
            "write-flash",
            "0x0", str(firmware)
        )

        print("\n[OK] Flash erased and firmware installed!")

    except subprocess.CalledProcessError as error:
        print(f"\n[ERROR] Operation failed: {error}")


if __name__ == "__main__":
    main()