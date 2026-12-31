"""Test tool for the Pi: operate FullDex or Kodi through a virtual keyboard and Xbox pad, and take screenshots.

usage: session.py STEP...
steps: wait:SECONDS  key:NAME[:HOLD]  pad:BUTTON[:HOLD]  grab:NAME  stat:SECONDS

Screenshots go to /tmp/grab and need the compiled fbgrab.c next to this file. The virtual devices
disappear when the script ends.
"""

import fcntl
import os
import struct
import subprocess
import sys
import time
from collections.abc import Iterable
from pathlib import Path

UNIT_NAME = os.environ.get("UNIT", "fulldex")
SCREENSHOTS = Path("/tmp/grab")

# Codes from linux/input-event-codes.h and linux/uinput.h.
KEYS = {"esc": 1, "backspace": 14, "tab": 15, "enter": 28, "lshift": 42, "f5": 63, "f8": 66, "f11": 87}
KEYS |= {"up": 103, "left": 105, "right": 106, "down": 108}
KEYS |= {"q": 16, "w": 17, "e": 18, "a": 30, "s": 31, "h": 35, "z": 44, "x": 45, "c": 46}
BUTTONS = {"a": 304, "b": 305, "x": 307, "y": 308, "lb": 310, "rb": 311, "select": 314, "start": 315, "guide": 316}
HAT = {"left": (16, -1), "right": (16, 1), "up": (17, -1), "down": (17, 1)}
STICK, TRIGGER, DPAD = (-32768, 32767), (0, 1023), (-1, 1)
PAD_AXES = {0: STICK, 1: STICK, 2: TRIGGER, 3: STICK, 4: STICK, 5: TRIGGER, 16: DPAD, 17: DPAD}
EV_SYN, EV_KEY, EV_ABS = 0, 1, 3
UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_ABSBIT, UI_DEV_CREATE = 0x40045564, 0x40045565, 0x40045567, 0x5501


def create_device(
    name: str, vendor: int, product: int, codes: Iterable[int], axes: dict[int, tuple[int, int]] | None = None
) -> int:
    """Create a virtual input device.

    Args:
        name: Name the device shows.
        vendor: USB vendor number.
        product: USB product number.
        codes: Key or button codes the device can send.
        axes: Smallest and largest value for each axis code.

    Returns:
        File descriptor. The device exists until it is closed.
    """
    device = os.open("/dev/uinput", os.O_WRONLY | os.O_NONBLOCK)
    fcntl.ioctl(device, UI_SET_EVBIT, EV_KEY)
    for code in codes:
        fcntl.ioctl(device, UI_SET_KEYBIT, code)
    smallest, largest = [0] * 64, [0] * 64
    if axes:
        fcntl.ioctl(device, UI_SET_EVBIT, EV_ABS)
        for code, (low, high) in axes.items():
            fcntl.ioctl(device, UI_SET_ABSBIT, code)
            smallest[code], largest[code] = low, high
    unused = [0] * 128
    os.write(
        device, struct.pack("80sHHHHI256i", name.encode(), 3, vendor, product, 0x0903, 0, *largest, *smallest, *unused)
    )
    fcntl.ioctl(device, UI_DEV_CREATE)
    return device


def press(device: int, kind: int, code: int, value: int, seconds: float) -> None:
    """Press a key, button or direction and let go again.

    Args:
        device: File descriptor from ``create_device``.
        kind: ``EV_KEY`` or ``EV_ABS``.
        code: Key, button or axis code.
        value: Value while pressed. Released is always 0.
        seconds: How long to hold it.
    """
    for current, pause in ((value, seconds), (0, 0.15)):
        os.write(device, struct.pack("llHHi", 0, 0, kind, code, current) + struct.pack("llHHi", 0, 0, EV_SYN, 0, 0))
        time.sleep(pause)


def processor_seconds() -> float:
    """Read how much processor time the tested service's main process has used.

    Returns:
        Seconds, summed over all cores.
    """
    query = ["systemctl", "show", "--property=MainPID", "--value", UNIT_NAME]
    process = subprocess.check_output(query, text=True).strip()
    fields = Path(f"/proc/{process}/stat").read_text().rsplit(")", 1)[1].split()
    return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")


def main(steps: list[str]) -> None:
    """Carry out the steps in order.

    Args:
        steps: Steps as described at the top of this file.
    """
    keyboard = create_device("fulldex test keyboard", 0x1234, 0x0001, range(1, 128))
    pad = None
    if any(step.startswith("pad:") for step in steps):
        pad = create_device("Xbox One S Controller", 0x045E, 0x02EA, BUTTONS.values(), PAD_AXES)
    SCREENSHOTS.mkdir(exist_ok=True)
    time.sleep(1)
    start = time.monotonic()
    for step in steps:
        action, name, hold = (*step.split(":"), "")[:3]
        seconds = float(hold or 0.12)
        elapsed = f"[{time.monotonic() - start:5.1f}]"
        if action == "wait":
            time.sleep(float(name))
        elif action == "key":
            press(keyboard, EV_KEY, KEYS[name], 1, seconds)
        elif action == "pad" and pad is not None:
            kind, (code, value) = (EV_ABS, HAT[name]) if name in HAT else (EV_KEY, (BUTTONS[name], 1))
            press(pad, kind, code, value, seconds)
        elif action == "grab":
            command = [Path(__file__).with_name("fbgrab"), SCREENSHOTS / f"{name}.ppm"]
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            print(elapsed, "screenshot", name, (result.stdout or result.stderr).splitlines()[-1:], flush=True)
        elif action == "stat":
            before = processor_seconds()
            time.sleep(float(name))
            cores = (processor_seconds() - before) / float(name)
            degrees = int(Path("/sys/class/thermal/thermal_zone0/temp").read_text()) / 1000
            print(f"{elapsed} {cores:.2f} of 4 cores, {degrees:.0f} °C", flush=True)
        else:
            sys.exit(f"unknown step: {step}")


if __name__ == "__main__":
    main(sys.argv[1:])
