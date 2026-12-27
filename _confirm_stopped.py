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
print("deploy 3332 alive", any(pid == 3332 for pid, _, _ in rows))
by_pid = {pid: (ppid, exe) for pid, ppid, exe in rows}
for pid, ppid, exe in rows:
    if exe.lower() in ("disc.exe", "grok.exe", "python.exe", "pythonw.exe", "powershell.exe"):
        parent = by_pid.get(ppid)
        pname = parent[1] if parent else "?"
        if exe.lower() == "powershell.exe" and (not parent or parent[1].lower() not in ("pythonw.exe", "python.exe", "disc.exe")):
            continue
        if exe.lower() in ("python.exe", "pythonw.exe") and pid not in (9016, 12336, 13148, 3332):
            # still print if parent is deploy-like
            if not parent or parent[1].lower() not in ("pythonw.exe",):
                continue
        print(f"{pid}|parent {ppid} {pname}|{exe}")

log = Path(r"C:\mud\disc-deploy.log")
print("deploy log mtime", datetime.datetime.fromtimestamp(log.stat().st_mtime).strftime("%H:%M:%S"))
print(log.read_text(encoding="utf-8").splitlines()[-3:])

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_deploy_disc_agentfix|play_session|spectator|_mapgo|grok.exe. -r 06e71c5a') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print("=== still ===")
print(r.stdout)
