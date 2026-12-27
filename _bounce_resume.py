"""Resume the stable hunt after the bounce fix. Starts the map walker only."""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
stop = ROOT / "mapgo.stop"
if stop.exists():
    stop.unlink()
    print("REMOVED stop")

ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '_mapgo|play_session|spectator' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(ps)
if "_mapgo.py" in ps:
    print("ALREADY RUNNING")
    raise SystemExit(1)

dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
proc = subprocess.Popen(
    [
        r"C:\Python\Python312\pythonw.exe",
        "-u",
        r"\\flamingo\mud\_mapgo.py",
        "hunt",
        dest,
    ],
    cwd=r"C:\mud",
    creationflags=0x08000000,
)
print("STARTED", proc.pid)
time.sleep(3)
pidfile = ROOT / "mapgo.pid"
print("PIDFILE", pidfile.read_text(encoding="utf-8").strip() if pidfile.exists() else "missing")
print((ROOT / "mapgo.log").read_text(encoding="utf-8", errors="replace"))
