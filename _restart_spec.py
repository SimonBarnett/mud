"""Restart spectator only. Leave the hunt and play session running."""
import subprocess
import time
import urllib.request
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match 'spectator\\.py') } | ForEach-Object { $_.ProcessId }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
for line in r.stdout.splitlines():
    pid = line.strip()
    if pid.isdigit():
        subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True, creationflags=0x08000000)
        print("STOPPED", pid)
time.sleep(0.6)
proc = subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"C:\mud\spectator.py"],
    cwd=r"C:\mud",
    creationflags=0x08000000,
)
print("STARTED", proc.pid)
for _ in range(20):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=2) as resp:
            print("HTTP", resp.status)
            break
    except Exception as exc:
        print("WAIT", type(exc).__name__)
        time.sleep(0.4)
print("HUNT PID", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8") if Path(r"C:\mud\mapgo.pid").exists() else "missing")
print("LOG TAIL")
print("\n".join(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-4:]))
