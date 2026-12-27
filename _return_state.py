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
cmds = Path(r"C:\mud\cmds.txt")
print("CMDS", time.strftime("%H:%M:%S", time.localtime(cmds.stat().st_mtime)))
print("NOW", time.strftime("%H:%M:%S"))
lines = cmds.read_text(encoding="utf-8", errors="replace").splitlines()
print("TAIL")
print("\n".join(lines[-15:]))

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'bow lanfear'")
print("---SINCE BOW---")
print(plain[idx:idx+3500] if idx >= 0 else "no bow")
print("---TAIL---")
print(plain[-1800:])
