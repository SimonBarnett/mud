"""Snapshot hunt, session, and file times. No commands."""
import subprocess
import time
from pathlib import Path

now = time.time()
for name in ("mapgo.log", "mapgo.pid", "cmds.txt", "play-console.txt", "mapgo.stop"):
    path = Path(r"C:\mud") / name
    if not path.exists():
        print(name, "missing")
        continue
    age = now - path.stat().st_mtime
    print(f"{name} age_s={age:.1f} size={path.stat().st_size}")

ps = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(ps)
print("=== mapgo tail ===")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace")[-800:])
print("=== cmds tail ===")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-15:]))
