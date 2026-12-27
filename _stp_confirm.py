import datetime
import subprocess
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo\\.py|_morpork\\.py|_qfil\\.py|play_session|spectator') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print(r.stdout or "(none)")
for name in ("cmds.txt", "mapgo.log", "play-console.txt"):
    p = Path(r"C:\mud") / name
    print(name, datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%H:%M:%S"))
print("cmds tail")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-5:]))
print("mapgo tail")
print("\n".join(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-4:]))
