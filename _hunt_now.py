"""One-shot hunt status. No commands."""
import subprocess
from pathlib import Path
import re

print("pidfile", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip() if Path(r"C:\mud\mapgo.pid").exists() else "missing")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
ps = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '_mapgo|_cyclewatch|play_session|spectator' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(ps)
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-12000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
print(plain[-2500:])
