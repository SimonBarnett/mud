"""Current hunt and loot alias state. No commands."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

pid_path = Path(r"C:\mud\mapgo.pid")
print("PIDFILE", pid_path.read_text(encoding="utf-8").strip() if pid_path.exists() else "missing")
log = Path(r"C:\mud\mapgo.log")
print(log.read_text(encoding="utf-8", errors="replace")[-600:] if log.exists() else "no log")
ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '_mapgo|play_session' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(ps)
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-4000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
print(plain[-1400:])
print("CMDS", Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-5:])
