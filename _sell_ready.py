"""Check shop, hunt, and writers before selling. No commands."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

print("PIDFILE", Path(r"C:\mud\mapgo.pid").exists())
print("LOGTAIL")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace")[-200:])
ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(ps)
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-3500:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
print(plain[-1600:])
