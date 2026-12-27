import re
import subprocess
import time
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo\\.py|_qfil\\.py|play_session|spectator') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)
for name in ("cmds.txt", "play-console.txt", "mapgo.log", "mapgo.pid"):
    p = Path(r"C:\mud") / name
    if p.exists():
        print(name, time.strftime("%H:%M:%S", time.localtime(p.stat().st_mtime)), p.stat().st_size)
    else:
        print(name, "MISSING")
print("NOW", time.strftime("%H:%M:%S"))
print("MAPGO")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'spw'")
print("---AFTER SPW---")
print(plain[idx:idx+500] if idx >= 0 else "no spw")
print("---TAIL---")
print(plain[-1400:])
