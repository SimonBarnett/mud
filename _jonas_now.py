import subprocess
import hunt_loop as h
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo\\.py|_qfil\\.py|play_session') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)
print("mapgo.pid", Path(r"C:\mud\mapgo.pid").exists())
print(h.plain(h.send("look", timeout=20)))
print("DONE")
