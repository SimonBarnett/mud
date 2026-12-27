"""Check spectator and recent command echoes. No game commands."""
from __future__ import annotations

import subprocess
from pathlib import Path

ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|pythonw' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(ps)

# Last command echoes and whether the newest queued lines were sent.
plain_tail = Path(r"C:\mud\play-console.txt").read_bytes()[-80000:].decode("utf-8", errors="replace")
import re
plain = re.sub(r"\x1b\[[0-9;]*m", "", plain_tail)
echoes = re.findall(r">> '([^']*)'", plain)
print("ECHOES", echoes[-15:])
print("CONSOLE MTIME CHECK done")
