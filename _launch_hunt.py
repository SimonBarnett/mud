import subprocess
import time
from pathlib import Path

proc = subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"C:\mud\_hunt_dest.py"],
    cwd=r"C:\mud",
    creationflags=0x08000000,
)
print("STARTED", proc.pid)
time.sleep(6)
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
print("PID", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8") if Path(r"C:\mud\mapgo.pid").exists() else "missing")
print("CMDS")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-5:]))
