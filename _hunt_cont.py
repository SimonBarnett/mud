"""Hunt continue status. No game commands."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(r"C:\mud")
pid = (ROOT / "mapgo.pid").read_text(encoding="utf-8").strip() if (ROOT / "mapgo.pid").exists() else ""
print("PIDFILE", pid or "missing")
print("STOP", (ROOT / "mapgo.stop").exists())
print("LOG")
print((ROOT / "mapgo.log").read_text(encoding="utf-8", errors="replace"))

ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print("PROCS")
print(ps)

cmds = (ROOT / "cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("CMDS TAIL")
for line in cmds[-8:]:
    print(repr(line))

raw = (ROOT / "play-console.txt").read_bytes()[-7000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
print("CONSOLE")
print(plain[-2200:])
