"""Restart spectator and the exit stall watcher. Sends no Discworld commands."""
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(r"C:\mud")
subprocess.check_call(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Stop-Process -Id 15432,15984 -Force -ErrorAction SilentlyContinue",
    ],
    creationflags=0x08000000,
)
time.sleep(1)
subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"C:\mud\spectator.py"],
    cwd=str(ROOT),
    creationflags=0x00000008 | 0x08000000,
)
for _ in range(40):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=2) as reply:
            print("HTTP", reply.status)
            break
    except Exception:
        time.sleep(1)
else:
    print("HTTP down")
time.sleep(8)
print("FIX", (ROOT / "map-fix.json").read_text(encoding="utf-8"))
