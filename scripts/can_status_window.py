#!/usr/bin/env python3
"""Read-only CAN status window for the PiPER follower and leader.

This does not enable motors, home, calibrate, connect a robot, transmit CAN,
reset an interface, or move either arm. It only reads interface state and
listens for frames that are already on the bus.

Launch:
    python3 /home/rafael/piper-lerobot/scripts/can_status_window.py
"""

from __future__ import annotations

import json
import socket
import struct
import subprocess
import threading
import time
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path

BUSES = (
    ("can0", "follower"),
    ("can1", "leader"),
)
EXPECTED_BITRATE = 1_000_000
FRAME_WINDOW_S = 2.0
REFRESH_MS = 1000
STATUS_FRAME_ID = 0x2A1

CAN_EFF_FLAG = 0x80000000
CAN_RTR_FLAG = 0x40000000
CAN_ERR_FLAG = 0x20000000
CAN_SFF_MASK = 0x000007FF
CAN_EFF_MASK = 0x1FFFFFFF
CAN_FRAME_FMT = "=IB3x8s"

SILENT_HELP = (
    "If a bus is silent: lights can stay on even when no frames arrive. "
    "Check that arm's 24 V power, USB adapter, and CAN cable. "
    "Do not start record or deploy until both buses show frames arriving."
)


@dataclass
class BusStatus:
    name: str
    role: str
    present: bool
    operstate: str
    can_state: str
    bitrate: str
    frames: str
    power: str
    good: bool
    detail: str


class PassiveListener:
    """Receive-only SocketCAN listener. Never sends a frame."""

    def __init__(self, iface: str) -> None:
        self.iface = iface
        self._lock = threading.Lock()
        self._last_data = 0.0
        self._last_status = 0.0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name=f"listen-{iface}", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def last_data_age(self) -> float | None:
        with self._lock:
            if self._last_data == 0.0:
                return None
            return time.monotonic() - self._last_data

    def saw_status_recently(self) -> bool:
        with self._lock:
            if self._last_status == 0.0:
                return False
            return (time.monotonic() - self._last_status) <= FRAME_WINDOW_S

    def _mark(self, status_frame: bool) -> None:
        now = time.monotonic()
        with self._lock:
            self._last_data = now
            if status_frame:
                self._last_status = now

    def _run(self) -> None:
        sock: socket.socket | None = None
        while not self._stop.is_set():
            if not Path(f"/sys/class/net/{self.iface}").exists():
                if sock is not None:
                    sock.close()
                    sock = None
                self._stop.wait(0.4)
                continue
            if sock is None:
                try:
                    sock = socket.socket(socket.AF_CAN, socket.SOCK_RAW, socket.CAN_RAW)
                    sock.bind((self.iface,))
                    sock.settimeout(0.2)
                except OSError:
                    if sock is not None:
                        sock.close()
                    sock = None
                    self._stop.wait(0.4)
                    continue
            try:
                frame = sock.recv(16)
            except TimeoutError:
                continue
            except OSError:
                sock.close()
                sock = None
                continue
            can_id, _dlc, _data = struct.unpack(CAN_FRAME_FMT, frame)
            if can_id & (CAN_ERR_FLAG | CAN_RTR_FLAG):
                continue
            raw_id = can_id & (CAN_EFF_MASK if can_id & CAN_EFF_FLAG else CAN_SFF_MASK)
            self._mark(raw_id == STATUS_FRAME_ID)
        if sock is not None:
            sock.close()


def read_iface(name: str) -> tuple[bool, str, str, str]:
    path = Path(f"/sys/class/net/{name}")
    if not path.exists():
        return False, "missing", "missing", "missing"
    operstate = (path / "operstate").read_text().strip().upper()
    can_state = "unknown"
    bitrate = "unknown"
    try:
        raw = subprocess.check_output(
            ["ip", "-json", "-details", "link", "show", name],
            text=True,
            timeout=1,
        )
        info = json.loads(raw)[0]
        data = info.get("linkinfo", {}).get("info_data", {})
        can_state = str(data.get("state") or "unknown")
        timing = data.get("bittiming") or {}
        if "bitrate" in timing:
            bitrate = str(timing["bitrate"])
        if info.get("operstate"):
            operstate = str(info["operstate"]).upper()
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError, IndexError, KeyError):
        pass
    return True, operstate, can_state, bitrate


def snapshot(name: str, role: str, listener: PassiveListener) -> BusStatus:
    present, operstate, can_state, bitrate = read_iface(name)
    if not present:
        return BusStatus(
            name=name,
            role=role,
            present=False,
            operstate="missing",
            can_state="missing",
            bitrate="missing",
            frames="interface missing",
            power="unknown",
            good=False,
            detail=f"{name} is missing. Plug in the {role} USB CAN adapter.",
        )

    age = listener.last_data_age()
    frames_ok = age is not None and age <= FRAME_WINDOW_S
    if frames_ok:
        frames = "frames arriving"
    else:
        frames = "no frames in the last 2 seconds"

    if listener.saw_status_recently():
        power = "on"
    else:
        power = "unknown"

    problems: list[str] = []
    if operstate != "UP":
        problems.append(f"operstate is {operstate}")
    if can_state != "ERROR-ACTIVE":
        problems.append(f"CAN state is {can_state}")
    if bitrate != str(EXPECTED_BITRATE):
        problems.append(f"bitrate is {bitrate}")
    if not frames_ok:
        problems.append("no data frames arriving")

    good = not problems
    if good:
        detail = f"{name} {role} is receiving frames."
    elif not frames_ok:
        detail = f"{name} {role} is silent."
    else:
        detail = f"{name} {role}: " + "; ".join(problems) + "."

    return BusStatus(
        name=name,
        role=role,
        present=True,
        operstate=operstate,
        can_state=can_state,
        bitrate=bitrate,
        frames=frames,
        power=power,
        good=good,
        detail=detail,
    )


class CanStatusWindow:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("PiPER CAN check")
        self.root.configure(bg="#f4f4f4")
        self.root.minsize(760, 280)
        self.listeners = {name: PassiveListener(name) for name, _role in BUSES}
        self.rows: dict[str, dict[str, tk.Label]] = {}

        pad = {"padx": 10, "pady": 4}
        header = tk.Label(
            self.root,
            text="Read-only. This window does not move the arms.",
            bg="#f4f4f4",
            fg="#333333",
            font=("Sans", 11),
            anchor="w",
        )
        header.pack(fill="x", padx=12, pady=(12, 4))

        table = tk.Frame(self.root, bg="#f4f4f4")
        table.pack(fill="both", expand=True, padx=12, pady=4)

        columns = (
            ("bus", "Bus"),
            ("result", "Check"),
            ("operstate", "operstate"),
            ("can_state", "CAN state"),
            ("bitrate", "bitrate"),
            ("frames", "frames"),
            ("power", "power"),
        )
        for col, (_key, title) in enumerate(columns):
            tk.Label(
                table,
                text=title,
                bg="#f4f4f4",
                fg="#555555",
                font=("Sans", 10, "bold"),
                anchor="w",
            ).grid(row=0, column=col, sticky="w", **pad)

        for row_index, (name, role) in enumerate(BUSES, start=1):
            labels: dict[str, tk.Label] = {}
            for col, (key, _title) in enumerate(columns):
                label = tk.Label(
                    table,
                    text="",
                    bg="#f4f4f4",
                    fg="#111111",
                    font=("Sans", 12, "bold") if key in {"bus", "result"} else ("Sans", 11),
                    anchor="w",
                )
                label.grid(row=row_index, column=col, sticky="w", **pad)
                labels[key] = label
            labels["bus"].configure(text=f"{name}  {role}")
            self.rows[name] = labels

        self.help = tk.Label(
            self.root,
            text=SILENT_HELP,
            bg="#f4f4f4",
            fg="#333333",
            font=("Sans", 11),
            wraplength=740,
            justify="left",
            anchor="w",
        )
        self.help.pack(fill="x", padx=12, pady=(8, 12))

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh()

    def refresh(self) -> None:
        statuses = [
            snapshot(name, role, self.listeners[name]) for name, role in BUSES
        ]
        any_silent = False
        any_missing = False
        for status in statuses:
            labels = self.rows[status.name]
            color = "#1b7f3a" if status.good else "#b42318"
            labels["result"].configure(text="GOOD" if status.good else "BAD", fg=color)
            labels["operstate"].configure(text=status.operstate)
            labels["can_state"].configure(text=status.can_state)
            labels["bitrate"].configure(text=status.bitrate)
            labels["frames"].configure(
                text=status.frames,
                fg="#1b7f3a" if status.frames == "frames arriving" else "#b42318",
            )
            labels["power"].configure(text=status.power)
            if not status.present:
                any_missing = True
            if status.frames != "frames arriving":
                any_silent = True

        if any_missing:
            self.help.configure(
                text=(
                    "If a bus is missing: plug in that arm's USB CAN adapter. "
                    + SILENT_HELP
                )
            )
        elif any_silent:
            self.help.configure(text=SILENT_HELP)
        else:
            self.help.configure(
                text="Both buses are receiving frames. You can continue to the pre-record check, record, or deploy."
            )
        self.root.after(REFRESH_MS, self.refresh)

    def close(self) -> None:
        for listener in self.listeners.values():
            listener.stop()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    CanStatusWindow().run()


if __name__ == "__main__":
    main()
