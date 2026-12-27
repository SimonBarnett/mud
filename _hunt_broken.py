"""Snapshot hunt state. No commands."""
import re
import subprocess
import time
from pathlib import Path

for name in ("mapgo.log", "mapgo.pid", "mapgo.stop", "cmds.txt", "play-console.txt"):
    path = Path(r"C:\mud") / name
    if path.exists():
        print(name, "age", round(time.time() - path.stat().st_mtime, 1))
    else:
        print(name, "missing")
out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-10000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
idx = plain.rfind("obvious exit")
print(plain[max(0, idx - 500): idx + 240] if idx >= 0 else plain[-1200:])
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
print("--- log ---")
log = Path(r"C:\mud\mapgo.log")
print(log.read_text(encoding="utf-8", errors="replace")[-500:] if log.exists() else "no log")
