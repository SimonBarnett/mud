"""Start the map hunt to New Bridge with no console window."""
import subprocess
import time
from pathlib import Path

stop = Path(r"C:\mud\mapgo.stop")
if stop.exists():
    stop.unlink()
    print("REMOVED stop")

dest = "a4a00bc993f97216ace642c94f4bf7cb5ced3764"
proc = subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"\\flamingo\mud\_mapgo.py", "hunt", dest],
    cwd=r"C:\mud",
    creationflags=0x08000000,
)
print("STARTED", proc.pid)
time.sleep(4)
print("MAPGO")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
print("PIDFILE", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8", errors="replace") if Path(r"C:\mud\mapgo.pid").exists() else "missing")
