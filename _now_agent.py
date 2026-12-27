import datetime
import subprocess
from pathlib import Path

print("now", datetime.datetime.now().strftime("%H:%M:%S"))
for name in ("disc.dll", "disc-agent.log", "disc-deploy.log"):
    p = Path(r"C:\mud") / name
    st = p.stat()
    print(name, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"), st.st_size)
live = Path(r"C:\mud\disc.dll").read_bytes()
print("live exit=", "exit=".encode("utf-16le") in live)
print("--- agent log ---")
print(Path(r"C:\mud\disc-agent.log").read_text(encoding="utf-8", errors="replace"))
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'disc|grok' -or ($_.CommandLine -and $_.CommandLine -match 'play_session|spectator|_mapgo\\.py') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.ParentProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)
