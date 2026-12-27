"""Check whether the palace-gate hunt is running. No commands."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import daftjunk_minimap

pid = Path(r"C:\mud\mapgo.pid")
print("PIDFILE", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
print("STOP", Path(r"C:\mud\mapgo.stop").exists())
print("LOG")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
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
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
fix = daftjunk_minimap.locate(text)
if not fix.get("room_id"):
    fix = daftjunk_minimap.locate(text)
print("FIX", {k: fix.get(k) for k in ("room_id", "name", "x", "y", "map")})
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-2500:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
print(plain[-1200:])
