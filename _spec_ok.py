"""Confirm spectator send page and that no command was queued."""
from __future__ import annotations

import subprocess
import urllib.request
from pathlib import Path

with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=10) as resp:
    page = resp.read().decode("utf-8", errors="replace")
print("STATUS", resp.status)
print("ENTER", "event.key !== 'Enter'" in page)
print("SUBMIT", "cmdbar.addEventListener('submit'" in page)
print("FETCH", "fetch('/cmd'" in page)

cmds = Path(r"C:\mud\cmds.txt")
print("CMDS", cmds.stat().st_size, cmds.read_text(encoding="utf-8", errors="replace").splitlines()[-1])

ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'spectator.py|play_session' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(ps)
