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
for name in ("mapgo.log", "mapgo.pid", "cmds.txt", "play-console.txt"):
    p = Path(r"C:\mud") / name
    if p.exists():
        st = p.stat()
        print(name, time.strftime("%H:%M:%S", time.localtime(st.st_mtime)), st.st_size)
    else:
        print(name, "missing")
print("NOW", time.strftime("%H:%M:%S"))
print("LOGTAIL")
print("\n".join(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
