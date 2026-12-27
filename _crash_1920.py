import ctypes
import datetime
import subprocess
from ctypes import wintypes
from pathlib import Path

print("now", datetime.datetime.now().strftime("%H:%M:%S"))
text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== resumes since 19:12 ===")
for ln in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in ln and "session.resume.started" in ln and ("T19:1" in ln or "T19:2" in ln):
        ts = ln.split('"ts":"', 1)[1][:23]
        pid = ln.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, "pid", pid)

print("=== h2 / surface since 19:12 ===")
for ln in text.splitlines():
    if "T19:1" not in ln and "T19:2" not in ln:
        continue
    if "h2 protocol" in ln or "surface channel failed" in ln or "closing the local" in ln or "stopped serving" in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        pid = ln.split('"pid":', 1)[1].split(",", 1)[0]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        err = ln.split('"error":"', 1)[1].split('"', 1)[0][:140] if '"error":"' in ln else ""
        print(ts, "pid", pid, msg, err)

# last lines of pids that died
for pid in ("11012",):
    lines = [ln for ln in text.splitlines() if f'"pid":{pid}' in ln]
    print("=== last", pid, "count", len(lines))
    for ln in lines[-6:]:
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        print(ts, msg)

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'disc|grok' -or ($_.CommandLine -and $_.CommandLine -match '_mapgo\\.py|play_session|spectator') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.ParentProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print("=== procs ===")
print(r.stdout)

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]
st = MEMORYSTATUSEX()
st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
print(f"mem load {st.dwMemoryLoad}% availMB {st.ullAvailPhys // (1024*1024)}")
