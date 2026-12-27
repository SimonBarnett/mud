import datetime
import subprocess
from pathlib import Path

print("now", datetime.datetime.now().strftime("%H:%M:%S"))
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_mapgo\\.py|play_session') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout or "NO_WRITER")
for name in ("mapgo.log", "cmds.txt", "play-console.txt"):
    p = Path(r"C:\mud") / name
    st = p.stat()
    print(name, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"))
print("pidfile", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8") if Path(r"C:\mud\mapgo.pid").exists() else "none")
