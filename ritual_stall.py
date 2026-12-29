"""Start the ritual stall monitor and record ritual progress.

The monitor wakes the disc agent when a walk or ritual fails, crashes,
or stops making progress. This module sends no Discworld commands.
"""
from __future__ import annotations

import atexit
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "ritual.log"
WAKE = ROOT / "agent-wake.json"
MONITOR_PID = ROOT / "ritual-monitor.pid"
PYTHONW = Path(r"C:\Python\Python312\pythonw.exe")

_kind = ""
_done = False


def note(line: str) -> None:
    stamp = time.strftime("%H:%M:%S")
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(f"{stamp} {line}\n")


def wake(kind: str, reason: str) -> None:
    payload = {
        "id": f"{kind}-{int(time.time())}",
        "kind": kind,
        "reason": reason,
        "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    tmp = WAKE.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload), encoding="utf-8")
    tmp.replace(WAKE)
    note(f"WAKE {kind} {reason}")


def _on_exit() -> None:
    if _done or not _kind:
        return
    note(f"FAULT {_kind} exited before it finished")


def begin(kind: str) -> None:
    """Mark a ritual started and launch the stall monitor for this process."""
    global _kind, _done
    _kind = kind
    _done = False
    note(f"START {kind} {os.getpid()}")
    atexit.register(_on_exit)
    start_monitor(kind, os.getpid())


def finish(line: str) -> None:
    global _done
    _done = True
    note(line)


def start_monitor(kind: str, pid: int) -> None:
    if MONITOR_PID.exists():
        old = MONITOR_PID.read_text(encoding="utf-8").strip()
        if old.isdigit() and _alive(int(old)):
            return
    subprocess.Popen(
        [str(PYTHONW), "-u", str(ROOT / "ritual_monitor.py"), kind, str(pid)],
        cwd=str(ROOT),
        creationflags=0x00000008 | 0x08000000,
        close_fds=True,
    )


def _alive(pid: int) -> bool:
    if pid <= 0:
        return False
    import ctypes

    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259
