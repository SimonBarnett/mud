import ctypes
import datetime
import subprocess
from ctypes import wintypes
from pathlib import Path

TH32CS_SNAPPROCESS = 0x00000002

class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260),
    ]

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
entry = PROCESSENTRY32W()
entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
rows = []
ok = kernel32.Process32FirstW(snap, ctypes.byref(entry))
while ok:
    rows.append((int(entry.th32ProcessID), int(entry.th32ParentProcessID), entry.szExeFile))
    ok = kernel32.Process32NextW(snap, ctypes.byref(entry))
kernel32.CloseHandle(snap)
print("now", datetime.datetime.now().strftime("%H:%M:%S"))
by = {pid: (ppid, exe) for pid, ppid, exe in rows}
for pid, ppid, exe in rows:
    if exe.lower() in ("disc.exe", "grok.exe", "powershell.exe") and (
        exe.lower() != "powershell.exe" or by.get(ppid, (0, ""))[1].lower() == "disc.exe" or pid in (15816,)
    ):
        print(f"{pid}|parent {ppid} {by.get(ppid,(0,'?'))[1]}|{exe}")
print("7864 alive", any(pid == 7864 for pid, _, _ in rows))
print("15816 alive", any(pid == 15816 for pid, _, _ in rows))
print("11012 alive", any(pid == 11012 for pid, _, _ in rows))

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or ($_.CommandLine -and $_.CommandLine -match '_mapgo\\.py route|play_session|spectator') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.ParentProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace", creationflags=0x08000000,
)
print(r.stdout)

text = Path(r"C:\Users\Administrator\.grok\logs\unified.jsonl").read_text(encoding="utf-8", errors="replace")
print("=== 7864 last ===")
lines = [ln for ln in text.splitlines() if '"pid":7864' in ln]
print("count", len(lines))
for ln in lines[-10:]:
    ts = ln.split('"ts":"', 1)[1][:23]
    msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
    print(ts, msg)
print("=== 7864 shutdown/h2 ===")
for ln in lines:
    if any(k in ln for k in ("h2 protocol", "stopped serving", "closing the local", "surface channel", "exited")):
        ts = ln.split('"ts":"', 1)[1][:23]
        msg = ln.split('"msg":"', 1)[1].split('"', 1)[0] if '"msg":"' in ln else ""
        print(ts, msg)
print("=== resumes 19: ===")
for ln in text.splitlines():
    if "06e71c5a-217d-4fcb-954f-89a45c6a4d49" in ln and "session.resume.started" in ln and "T19:" in ln:
        ts = ln.split('"ts":"', 1)[1][:23]
        pid = ln.split('"pid":', 1)[1].split(",", 1)[0]
        print(ts, pid)
print("agent log")
print(Path(r"C:\mud\disc-agent.log").read_text(encoding="utf-8", errors="replace"))
print("mapgo tail")
print("\n".join(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-5:]))
