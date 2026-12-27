"""See why the hunt watcher reported exit. No commands."""
import subprocess
import time
from pathlib import Path

for name in ("mapgo.log", "mapgo.pid", "mapgo.stop", "cmds.txt", "play-console.txt"):
    path = Path(r"C:\mud") / name
    if path.exists():
        print(name, "age", round(time.time() - path.stat().st_mtime, 1), "size", path.stat().st_size)
    else:
        print(name, "missing")
out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
print("--- log tail ---")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace")[-400:])
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
