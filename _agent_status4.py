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

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

def start(pid):
    h = kernel32.OpenProcess(0x1000, False, pid)
    if not h:
        return "?"
    c = FILETIME(); e = FILETIME(); k = FILETIME(); u = FILETIME()
    ok = kernel32.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u))
    kernel32.CloseHandle(h)
    if not ok:
        return "?"
    val = (c.dwHighDateTime << 32) | c.dwLowDateTime
    unix = val / 10_000_000 - 11644473600
    return datetime.datetime.fromtimestamp(unix, datetime.UTC).strftime("%H:%M:%S")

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
by_pid = {pid: (ppid, exe) for pid, ppid, exe in rows}
for pid, ppid, exe in rows:
    low = exe.lower()
    if low in ("disc.exe", "grok.exe", "dotnet.exe", "csc.exe", "vbcscompiler.exe") or (
        low in ("python.exe", "pythonw.exe") and pid in (9016, 12336, 13148)
    ):
        parent = by_pid.get(ppid)
        pname = parent[1] if parent else "?"
        print(f"{pid}|{start(pid)}|parent {ppid} {pname}|{exe}")

for label, path in (
    ("live exe", Path(r"C:\mud\disc.exe")),
    ("live dll", Path(r"C:\mud\disc.dll")),
    ("app exe", Path(r"C:\mud\host\app\disc.exe")),
    ("app dll", Path(r"C:\mud\host\app\disc.dll")),
    ("agent log", Path(r"C:\mud\disc-agent.log")),
):
    if path.exists():
        st = path.stat()
        print(label, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"))
    else:
        print("MISSING", label)

for label, path in (("live", Path(r"C:\mud\disc.dll")), ("app", Path(r"C:\mud\host\app\disc.dll"))):
    data = path.read_bytes()
    print(label, "watchdog", "disc-agent.log".encode("utf-16le") in data, "startup", "startup resume".encode("utf-16le") in data)

r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'disc|grok|dotnet' -or ($_.CommandLine -and $_.CommandLine -match 'play_session|spectator|_mapgo|_deploy_disc') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
)
print("=== cmd ===")
print(r.stdout)
