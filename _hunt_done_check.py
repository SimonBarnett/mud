"""Confirm the destination hunt finished and where Barleyfold is. No commands."""
import re
import subprocess
from pathlib import Path

print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
print("pid", Path(r"C:\mud\mapgo.pid").exists())
out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '_mapgo|play_session|spectator' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-8000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
idx = plain.rfind("obvious exit")
print(plain[max(0, idx - 450): idx + 220] if idx >= 0 else plain[-800:])
