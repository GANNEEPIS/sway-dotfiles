#!/usr/bin/env python3
"""Minimal cyber-purple Bluetooth TUI wrapper around bluetoothctl."""

import curses
import re
import subprocess
import time
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class BtDevice:
    mac: str
    name: str
    paired: bool = False
    trusted: bool = False
    connected: bool = False
    battery: Optional[int] = None


def run_bt(*args: str, timeout: int = 12) -> Tuple[int, str]:
    """Run bluetoothctl with arguments and return (returncode, combined output)."""
    try:
        proc = subprocess.run(
            ["bluetoothctl", *args],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (proc.stdout or "") + (proc.stderr or "")
        return proc.returncode, out.strip()
    except subprocess.TimeoutExpired:
        return 124, "Timed out"
    except FileNotFoundError:
        return 127, "bluetoothctl not found"


def get_powered() -> bool:
    """Return True if the default Bluetooth controller is powered on."""
    rc, out = run_bt("show", timeout=4)
    if rc != 0:
        return False
    return bool(re.search(r"^\s*Powered:\s+yes\b", out, re.MULTILINE))


def parse_device_info(mac: str, fallback_name: str) -> BtDevice:
    """Fetch and parse device properties via `bluetoothctl info <mac>`."""
    rc, out = run_bt("info", mac, timeout=4)
    dev = BtDevice(mac=mac, name=fallback_name)
    if rc != 0 or not out:
        return dev

    alias = re.search(r"^\s*Alias:\s+(.+)$", out, re.MULTILINE)
    name = re.search(r"^\s*Name:\s+(.+)$", out, re.MULTILINE)
    if alias and alias.group(1).strip():
        dev.name = alias.group(1).strip()
    elif name and name.group(1).strip():
        dev.name = name.group(1).strip()

    dev.paired = bool(re.search(r"^\s*Paired:\s+yes\b", out, re.MULTILINE))
    dev.trusted = bool(re.search(r"^\s*Trusted:\s+yes\b", out, re.MULTILINE))
    dev.connected = bool(re.search(r"^\s*Connected:\s+yes\b", out, re.MULTILINE))

    batt = re.search(r"^\s*Battery Percentage:.*\((\d+)\)", out, re.MULTILINE)
    if batt:
        dev.battery = int(batt.group(1))
    return dev


def load_devices() -> Tuple[bool, List[BtDevice]]:
    """Return controller power state and sorted device list."""
    powered = get_powered()
    rc, out = run_bt("devices", timeout=4)
    if rc != 0 or not out:
        return powered, []

    devices: List[BtDevice] = []
    for line in out.splitlines():
        match = re.match(r"^Device\s+([0-9A-Fa-f:]{17})\s+(.*)$", line.strip())
        if match:
            mac, raw_name = match.group(1), match.group(2).strip() or match.group(1)
            devices.append(parse_device_info(mac, raw_name))

    devices.sort(key=lambda d: (not d.connected, not d.paired, d.name.lower()))
    return powered, devices


def toggle_power(powered: bool) -> Tuple[bool, str]:
    """Enable or disable the Bluetooth controller."""
    if not powered:
        subprocess.run(["rfkill", "unblock", "bluetooth"], capture_output=True)
        rc, out = run_bt("power", "on", timeout=6)
        return rc == 0, "Bluetooth ON" if rc == 0 else (out or "Failed to power on")
    rc, out = run_bt("power", "off", timeout=6)
    return rc == 0, "Bluetooth OFF" if rc == 0 else (out or "Failed to power off")


def connect_or_disconnect(dev: BtDevice) -> str:
    """Toggle connection for a device, pairing and trusting if needed."""
    if dev.connected:
        rc, out = run_bt("disconnect", dev.mac, timeout=10)
        return f"Disconnected {dev.name}" if rc == 0 else f"Disconnect failed: {out}"

    if not dev.paired:
        rc, out = run_bt("pair", dev.mac, timeout=20)
        if rc != 0 and "AlreadyExists" not in out:
            return f"Pair failed: {out.splitlines()[-1] if out else rc}"
    if not dev.trusted:
        run_bt("trust", dev.mac, timeout=6)

    rc, out = run_bt("connect", dev.mac, timeout=15)
    if rc == 0:
        return f"Connected to {dev.name}"
    last = out.splitlines()[-1] if out else f"exit {rc}"
    return f"Connect failed: {last}"


def scan_devices(stdscr: "curses._CursesWindow", draw_fn) -> str:
    """Scan for nearby Bluetooth devices for 7 seconds."""
    draw_fn("Scanning for devices (7s)...")
    proc = subprocess.Popen(
        ["bluetoothctl", "--timeout", "7", "scan", "on"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 7.2
    stdscr.nodelay(True)
    try:
        while proc.poll() is None and time.monotonic() < deadline:
            ch = stdscr.getch()
            if ch in (ord("q"), 27):
                proc.terminate()
                return "Scan stopped"
            time.sleep(0.15)
    finally:
        stdscr.nodelay(False)
        if proc.poll() is None:
            proc.terminate()
    return "Scan complete"


def init_colors() -> None:
    """Initialize terminal-inherited color pairs matching Kitty cyber-purple."""
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_MAGENTA, -1)  # header / accent
    curses.init_pair(2, curses.COLOR_CYAN, -1)     # connected / keys
    curses.init_pair(3, curses.COLOR_GREEN, -1)    # power on / battery
    curses.init_pair(4, curses.COLOR_RED, -1)      # power off / error
    curses.init_pair(5, curses.COLOR_BLACK, curses.COLOR_MAGENTA)  # selected row


def main(stdscr: "curses._CursesWindow") -> None:
    curses.curs_set(0)
    init_colors()
    stdscr.keypad(True)

    powered, devices = load_devices()
    idx = 0
    status = "Ready"

    def draw(override_status: Optional[str] = None) -> None:
        nonlocal idx
        stdscr.erase()
        h, w = stdscr.getmaxyx()
        if h < 8 or w < 30:
            stdscr.addstr(0, 0, "Window too small")
            stdscr.refresh()
            return

        pwr_label = "ON" if powered else "OFF"
        pwr_attr = curses.color_pair(3) if powered else curses.color_pair(4)
        header = " Bluetooth Manager "
        stdscr.addstr(1, 2, header, curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(1, 2 + len(header) + 1, f"[{pwr_label}]", pwr_attr | curses.A_BOLD)
        stdscr.hline(2, 2, curses.ACS_HLINE, max(1, w - 4))

        list_top = 3
        list_bottom = h - 4
        visible_rows = max(1, list_bottom - list_top + 1)

        if not devices:
            msg = "No devices found. Press 's' to scan." if powered else "Bluetooth is OFF. Press 'p' to turn on."
            stdscr.addstr(list_top + 1, 4, msg[: w - 6], curses.A_DIM)
        else:
            idx = max(0, min(idx, len(devices) - 1))
            offset = max(0, idx - visible_rows + 1)
            for row, dev in enumerate(devices[offset : offset + visible_rows]):
                real_i = offset + row
                selected = real_i == idx
                tags = []
                if dev.connected:
                    tags.append("Connected")
                elif dev.paired:
                    tags.append("Paired")
                else:
                    tags.append("New")
                if dev.trusted:
                    tags.append("Trusted")
                if dev.battery is not None:
                    tags.append(f"{dev.battery}%")

                badge = f"[{' · '.join(tags)}]"
                line = f" {'❯' if selected else ' '} {dev.name}"
                avail = max(1, w - 4)
                pad_len = max(1, avail - len(line) - len(badge))
                full = (line + (" " * pad_len) + badge)[:avail]

                if selected:
                    attr = curses.color_pair(5) | curses.A_BOLD
                elif dev.connected:
                    attr = curses.color_pair(2) | curses.A_BOLD
                elif dev.paired:
                    attr = curses.A_NORMAL
                else:
                    attr = curses.A_DIM
                stdscr.addstr(list_top + row, 2, full, attr)

        stdscr.hline(h - 3, 2, curses.ACS_HLINE, max(1, w - 4))
        msg_line = (override_status or status)[: max(1, w - 4)]
        stdscr.addstr(h - 2, 2, msg_line, curses.color_pair(2))
        help_line = "Enter/c:Connect  s:Scan  p:Power  t:Trust  x:Remove  r:Refresh  q:Quit"
        stdscr.addstr(h - 1, 2, help_line[: max(1, w - 4)], curses.A_DIM)
        stdscr.refresh()

    while True:
        draw()
        ch = stdscr.getch()
        if ch in (ord("q"), 27):
            break
        elif ch in (curses.KEY_UP, ord("k")) and devices:
            idx = (idx - 1) % len(devices)
        elif ch in (curses.KEY_DOWN, ord("j")) and devices:
            idx = (idx + 1) % len(devices)
        elif ch == ord("r"):
            draw("Refreshing...")
            powered, devices = load_devices()
            status = f"Refreshed ({len(devices)} devices)"
        elif ch == ord("p"):
            draw("Toggling Bluetooth power...")
            _, status = toggle_power(powered)
            time.sleep(0.4)
            powered, devices = load_devices()
        elif ch == ord("s"):
            if not powered:
                toggle_power(False)
                time.sleep(0.4)
                powered = True
            status = scan_devices(stdscr, draw)
            powered, devices = load_devices()
        elif ch in (10, 13, curses.KEY_ENTER, ord("c")) and devices:
            dev = devices[idx]
            action = "Disconnecting" if dev.connected else "Connecting"
            draw(f"{action} {dev.name}...")
            status = connect_or_disconnect(dev)
            powered, devices = load_devices()
        elif ch == ord("t") and devices:
            dev = devices[idx]
            cmd = "untrust" if dev.trusted else "trust"
            rc, out = run_bt(cmd, dev.mac, timeout=6)
            status = f"{'Untrusted' if dev.trusted else 'Trusted'} {dev.name}" if rc == 0 else out
            powered, devices = load_devices()
        elif ch == ord("x") and devices:
            dev = devices[idx]
            draw(f"Removing {dev.name}...")
            rc, out = run_bt("remove", dev.mac, timeout=8)
            status = f"Removed {dev.name}" if rc == 0 else out
            powered, devices = load_devices()


if __name__ == "__main__":
    curses.wrapper(main)
