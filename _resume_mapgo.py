import subprocess
import time
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '\\\\_mapgo\\.py|/_mapgo\\.py|\\\\_morpork\\.py|\\\\_qfil\\.py') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print("writers", r.stdout.strip() or "(none)")
if (r.stdout or "").strip():
    raise SystemExit(2)

flags = 0x08000000 | 0x00000008 | 0x00000200
proc = subprocess.Popen(
    [r"C:\Python\Python312\python.exe", "-u", r"\\flamingo\mud\_mapgo.py", "route", "Morpork", "57"],
    cwd=r"C:\mud",
    creationflags=flags,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
print("started", proc.pid)
time.sleep(4)
print("alive", proc.poll())
print("mapgo", Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-8:])
print("cmds", Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-5:])
