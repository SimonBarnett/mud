import datetime
import subprocess
from pathlib import Path

print("now", datetime.datetime.now().strftime("%H:%M:%S"))
for name in ("play-console.txt", "cmds.txt", "disc-agent.log"):
    p = Path(r"C:\mud") / name
    st = p.stat()
    print(name, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"), st.st_size)

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match 'play_session|spectator|_mapgo\\.py|_roommap') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-2500:].decode("utf-8", "replace")
print(raw)
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-15:]))
