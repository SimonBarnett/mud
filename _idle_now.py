import subprocess
import time
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo|_cyclewatch|play_session|spectator') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)
print("NOW", time.strftime("%H:%M:%S"))
print("PIDFILE", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip() if Path(r"C:\mud\mapgo.pid").exists() else "missing")
print("LOG")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
