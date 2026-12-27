import re
import subprocess
import time
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match 'python') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("PROCS")
print(r.stdout)
cmds_p = Path(r"C:\mud\cmds.txt")
con_p = Path(r"C:\mud\play-console.txt")
print("CMDS", time.strftime("%H:%M:%S", time.localtime(cmds_p.stat().st_mtime)), "size", cmds_p.stat().st_size)
print("CON", time.strftime("%H:%M:%S", time.localtime(con_p.stat().st_mtime)))
print("NOW", time.strftime("%H:%M:%S"))
lines = cmds_p.read_text(encoding="utf-8", errors="replace").splitlines()
print("CMDS_TAIL")
print("\n".join(lines[-8:]))

plain = re.sub(r"\x1b\[[0-9;]*m", "", con_p.read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# last lead replies
idx = plain.rfind(">> 'lead dobin'")
print("LAST_LEAD_IDX", idx)
print(plain[idx:idx+700] if idx >= 0 else "no lead")
print("---TAIL---")
print(plain[-1600:])

# count recent lead outcomes in last 30k
tail = plain[-40000:].lower()
print("none of it", tail.count("having none of it"))
print("not feel up", tail.count("don't feel up to leading") + tail.count("do not feel up to leading"))
print("follows", tail.count("follows you"))
print("following", tail.count("following"))
