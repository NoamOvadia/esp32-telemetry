"""Upload device_files to an ESP32, restart it, and stream its serial output."""

import argparse
import codecs
import importlib.util
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

DEVICE_FILES = Path(__file__).resolve().parent / "device_files"
COMMAND_TIMEOUT = 90
RELEASE_TIMEOUT = 5
SERIAL_STARTUP_DELAY = "8"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", help="Serial port, e.g. COM7 or /dev/cu.usbmodem101")
    return parser.parse_args()


def select_port(port: str | None) -> str:
    if port:
        return port
    from serial.tools import list_ports

    ports = sorted(p.device for p in list_ports.comports() if p.vid is not None)
    if not ports:
        raise RuntimeError("No USB serial ports found. Connect the board or use --port.")
    if len(ports) == 1:
        return ports[0]
    for index, name in enumerate(ports, 1):
        print(f"{index}: {name}", flush=True)
    answer = input("Select port number: ").strip()
    if not answer.isdigit() or not 1 <= int(answer) <= len(ports):
        raise RuntimeError("Invalid port selection.")
    return ports[int(answer) - 1]


def port_holders(port: str) -> dict[int, str]:
    """Find holders of both macOS serial aliases without matching other ports."""
    lsof = shutil.which("lsof")
    if lsof is None:
        raise RuntimeError("lsof is required to check whether the port is busy.")
    paths = {port}
    if port.startswith("/dev/cu."):
        paths.add(port.replace("/dev/cu.", "/dev/tty.", 1))
    elif port.startswith("/dev/tty."):
        paths.add(port.replace("/dev/tty.", "/dev/cu.", 1))
    existing = sorted(path for path in paths if Path(path).exists())
    if not existing:
        raise RuntimeError(f"Serial port does not exist: {port}")
    result = subprocess.run(
        [lsof, "-nP", "-Fpc", "--", *existing],
        capture_output=True, text=True, timeout=10, check=False,
    )
    if result.returncode not in (0, 1) or result.stderr.strip():
        raise RuntimeError(f"Cannot inspect port holders: {result.stderr.strip()}")
    holders: dict[int, str] = {}
    pid = None
    for line in result.stdout.splitlines():
        if line.startswith("p"):
            pid = int(line[1:])
            holders[pid] = "unknown"
        elif line.startswith("c") and pid is not None:
            holders[pid] = line[1:]
    return holders


def windows_device_name(port: str) -> str:
    """Resolve a COM port to its exact Windows kernel device name."""
    import ctypes
    from ctypes import wintypes

    if not re.fullmatch(r"COM[1-9][0-9]*", port, re.IGNORECASE):
        raise RuntimeError("Windows port release requires a COM name, e.g. COM7.")
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    query = kernel.QueryDosDeviceW
    query.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    query.restype = wintypes.DWORD
    buffer = ctypes.create_unicode_buffer(32768)
    if not query(port.upper(), buffer, len(buffer)):
        raise ctypes.WinError(ctypes.get_last_error())
    return buffer.value


def windows_port_holders(port: str) -> dict[int, str]:
    """Use an already configured Sysinternals Handle to inspect a COM device."""
    import ctypes
    import winreg

    executable = shutil.which("handle64.exe") or shutil.which("handle.exe")
    if executable is None:
        raise RuntimeError("Install Microsoft Sysinternals Handle on PATH or close the port manually.")
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Sysinternals\Handle") as key:
            accepted, _ = winreg.QueryValueEx(key, "EulaAccepted")
    except FileNotFoundError as exc:
        raise RuntimeError("Run Handle manually and review its license before using port release.") from exc
    if accepted != 1:
        raise RuntimeError("Handle license must be accepted manually first.")
    if not ctypes.windll.shell32.IsUserAnAdmin():
        raise RuntimeError("Handle requires Administrator privileges; close the port manually or rerun elevated.")
    device = windows_device_name(port)
    result = subprocess.run(
        [executable, "-nobanner", "-a", device],
        capture_output=True, text=True, errors="replace", timeout=10, check=False,
    )
    if result.returncode != 0 or result.stderr.strip():
        raise RuntimeError(f"Handle inspection failed: {result.stderr.strip() or result.stdout.strip()}")
    holders: dict[int, str] = {}
    pattern = r"^(.+?)\s+pid:\s*(\d+)\s+type:\s*\S+\s+[0-9A-Fa-f]+:\s*(.+?)\s*$"
    for line in result.stdout.splitlines():
        match = re.match(pattern, line)
        if match and match[3].casefold() == device.casefold():
            holders[int(match[2])] = match[1].strip()
    if not holders and result.stdout.strip() != "No matching handles found.":
        raise RuntimeError("Handle output could not identify the exact port holder. Close it manually.")
    return holders


def windows_port_available(port: str) -> bool:
    from serial import Serial, SerialException

    try:
        with Serial(port, baudrate=115200, timeout=0.2):
            return True
    except SerialException:
        return False


def release_windows_port(port: str) -> None:
    """Terminate only explicitly approved holders, then verify port access."""
    if windows_port_available(port):
        return
    holders = windows_port_holders(port)
    if not holders:
        raise RuntimeError("Port is unavailable but no holder was found. Check the device and driver.")
    for pid, name in holders.items():
        if pid in (0, 1, 4, os.getpid(), os.getppid()):
            raise RuntimeError(f"Refusing to terminate a protected process: {pid}.")
        answer = input(
            f"Port {port} is held by {name} (PID {pid}). Force terminate it? "
            "Unsaved work may be lost. [y/N]: "
        ).strip().lower()
        if answer not in ("y", "yes"):
            raise RuntimeError("Port release cancelled; upload was not started.")
        current = windows_port_holders(port)
        if pid not in current:
            continue
        if current[pid] != name:
            raise RuntimeError("Port holder changed; rerun to review the new process.")
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/F"],
            capture_output=True, text=True, timeout=10, check=True,
        )
    deadline = time.monotonic() + RELEASE_TIMEOUT
    while not windows_port_available(port):
        if time.monotonic() >= deadline:
            raise RuntimeError("Port is still unavailable. Close its application manually and retry.")
        time.sleep(0.2)


def release_port(port: str) -> None:
    """Request explicit permission before terminating each port holder."""
    if sys.platform == "win32":
        release_windows_port(port)
        return
    if sys.platform != "darwin":
        print("Automatic port release is available on macOS and Windows only.", flush=True)
        return
    holders = port_holders(port)
    for pid, name in holders.items():
        if pid in (os.getpid(), os.getppid(), 1):
            raise RuntimeError(f"Refusing to terminate the uploader or its parent: {pid}.")
        print(f"Port {port} is held by {name} (PID {pid}).", flush=True)
        answer = input(
            f"Send SIGTERM to {name} (PID {pid})? The entire application may close. [y/N]: "
        ).strip().lower()
        if answer not in ("y", "yes"):
            raise RuntimeError("Port release cancelled; upload was not started.")
        # Check again after the prompt: the original holder may have exited.
        current = port_holders(port)
        if pid not in current:
            continue
        if current[pid] != name:
            raise RuntimeError("Port holder changed; rerun to review the new process.")
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            print(f"Process {pid} has already exited.", flush=True)
        except PermissionError as exc:
            raise RuntimeError(f"No permission to terminate PID {pid}.") from exc
    deadline = time.monotonic() + RELEASE_TIMEOUT
    while port_holders(port):
        if time.monotonic() >= deadline:
            raise RuntimeError("Port is still busy. Close its application manually and retry.")
        time.sleep(0.2)


def collect_files() -> list[Path]:
    if not DEVICE_FILES.is_dir():
        raise RuntimeError(f"Missing folder: {DEVICE_FILES}")
    items = []
    for item in sorted(DEVICE_FILES.rglob("*")):
        relative = item.relative_to(DEVICE_FILES)
        if any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            continue
        if item.is_symlink():
            raise RuntimeError(f"Symbolic links are not supported: {relative}")
        if item.is_file():
            items.append(item)
    if not items:
        raise RuntimeError("device_files contains no files to upload.")
    return items


def upload_files(port: str, files: list[Path]) -> None:
    """Copy files in one connection, preserving their relative directories."""
    command = [
        sys.executable, "-m", "mpremote", "connect", port,
        "sleep", SERIAL_STARTUP_DELAY, "resume",
        "exec", "print('ESP32 connection OK')", "+",
    ]
    directories = sorted(
        {parent for item in files for parent in item.relative_to(DEVICE_FILES).parents
         if parent != Path(".")},
        key=lambda path: (len(path.parts), path.as_posix()),
    )
    if directories:
        # Only an existing directory is acceptable; other mkdir errors propagate.
        code = "import os\n"
        for directory in directories:
            target = "/" + directory.as_posix()
            code += (
                f"try:\n os.mkdir({target!r})\n"
                f"except OSError:\n if not os.stat({target!r})[0] & 0x4000:\n  raise\n"
            )
        command.extend(["exec", code, "+"])
    for item in files:
        target = ":/" + item.relative_to(DEVICE_FILES).as_posix()
        print(f"Uploading {target}", flush=True)
        command.extend(["fs", "cp", str(item), target, "+"])
    command.append("disconnect")
    print(f"Waiting {SERIAL_STARTUP_DELAY} seconds for ESP32 to be ready...", flush=True)
    subprocess.run(command, timeout=COMMAND_TIMEOUT, check=True)


def reset_esp32(port: str) -> None:
    print("Restarting ESP32.", flush=True)
    print(f"Waiting {SERIAL_STARTUP_DELAY} seconds for ESP32 to be ready...", flush=True)
    subprocess.run(
        [
            sys.executable, "-m", "mpremote", "connect", port,
            "sleep", SERIAL_STARTUP_DELAY, "reset",
        ],
        timeout=COMMAND_TIMEOUT,
        check=True,
    )


def monitor_port(port: str) -> None:
    """Stream device output to the host console until interrupted."""
    from serial import Serial

    decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
    print("Listening to device logs. Press Ctrl+C or Stop in PyCharm to stop.", flush=True)
    with Serial(port, baudrate=115200, timeout=0.2) as connection:
        while True:
            data = connection.read(connection.in_waiting or 1)
            if data:
                print(decoder.decode(data), end="", flush=True)


def main() -> int:
    args = parse_args()
    try:
        for module in ("mpremote", "serial"):
            if importlib.util.find_spec(module) is None:
                raise RuntimeError("Missing dependencies. Install mpremote and pyserial first.")
        files = collect_files()
        port = select_port(args.port)
        print(f"Selected port: {port}", flush=True)
        release_port(port)
        upload_files(port, files)
        print("Upload completed.", flush=True)
        reset_esp32(port)
        monitor_port(port)
        return 0
    except (RuntimeError, OSError, ValueError, EOFError, subprocess.SubprocessError) as exc:
        print(f"Upload or monitoring failed: {exc}", flush=True)
        return 1
    except KeyboardInterrupt:
        print("Upload or monitoring interrupted.", flush=True)
        return 130


if __name__ == "__main__":
    sys.exit(main())
