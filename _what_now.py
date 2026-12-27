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
print("CMDS", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\cmds.txt").stat().st_mtime)))
print("CON", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\play-console.txt").stat().st_mtime)))
print("NOW", time.strftime("%H:%M:%S"))
lines = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("TAIL")
print("\n".join(lines[-8:]))

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# after the lesson
idx = plain.rfind("You finish learning 11 levels of adventuring.movement.riding.horse")
chunk = plain[idx:] if idx >= 0 else plain[-20000:]
flat = re.sub(r"\s+", " ", chunk).lower()
print("AFTER LESSON none", flat.count("having none of it"))
print("AFTER LESSON feel up", flat.count("feel up to leading"))
print("AFTER LESSON follow", flat.count("begins to follow"), flat.count("starts to follow"))
print("---LAST LEADS---")
parts = chunk.split(">> 'lead dobin'")
for part in parts[-4:]:
    print(re.sub(r"\s+", " ", part)[:240])
    print("---")
print("---LAST SCORE---")
s = plain.rfind(">> 'score'")
print(plain[s:s+500] if s >= 0 else "no score")
print("---RIDING SKILLS AFTER LESSON---")
# any skills riding after lesson
pos = plain.find(">> 'skills adventuring.movement.riding.horse'", idx if idx >= 0 else 0)
print("riding skills after lesson", pos)
if pos >= 0:
    print(plain[pos:pos+350])
print("---TAIL---")
print(plain[-900:])
