"""Check whether the hunt is still fighting and armed. No commands."""
import subprocess
import time
from pathlib import Path
import re

print("pidfile", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip() if Path(r"C:\mud\mapgo.pid").exists() else "missing")
for name in ("mapgo.log", "cmds.txt", "play-console.txt"):
    path = Path(r"C:\mud") / name
    print(name, "age", round(time.time() - path.stat().st_mtime, 1))
out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '_mapgo|_cyclewatch|play_session' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-6000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
print(plain[-2200:])
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-10:]))
print("--- log ---")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace")[-200:])
