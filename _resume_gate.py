"""Start the palace-gate hunt with no console window."""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

stop = Path(r"C:\mud\mapgo.stop")
if stop.exists():
    stop.unlink()
    print("REMOVED stop")

dest = "1c08ecf555038e329c15c07650d1a852907c6e81"
proc = subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"\\flamingo\mud\_mapgo.py", "hunt", dest],
    cwd=r"C:\mud",
    creationflags=0x08000000,
)
print("STARTED", proc.pid)
time.sleep(6)
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
pid = Path(r"C:\mud\mapgo.pid")
print("PIDFILE", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
