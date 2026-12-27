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
want_pids = {13872, 9016, 12336, 13148}
by_pid = {pid: (ppid, exe) for pid, ppid, exe in rows}
for pid, ppid, exe in rows:
    low = exe.lower()
    if low in ("disc.exe", "grok.exe", "python.exe", "pythonw.exe", "bob-ear.exe") or pid in want_pids:
        parent = by_pid.get(ppid)
        pname = parent[1] if parent else "?"
        print(f"{pid}|parent {ppid} {pname}|{exe}")

print("deploy pid alive", any(pid == 13872 for pid, _, _ in rows))

for p in (
    Path(r"C:\mud\disc.exe"),
    Path(r"C:\mud\disc.dll"),
    Path(r"C:\mud\host\app\disc.exe"),
    Path(r"C:\mud\host\app\disc.dll"),
    Path(r"C:\mud\disc-agent.log"),
    Path(r"C:\mud\disc-deploy.log"),
):
    if p.exists():
        st = p.stat()
        print(p.name, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"))
    else:
        print("MISSING", p)

live = Path(r"C:\mud\disc.dll").read_bytes()
print("live dll has watchdog", "disc-agent.log".encode("utf-16le") in live)

# command lines for grok and python mud
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or $_.Name -eq 'disc.exe' -or ($_.CommandLine -and ($_.CommandLine -match 'play_session|spectator|_mapgo|_deploy_disc')) } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
)
print("=== cmdlines ===")
print(r.stdout)
if r.stderr.strip():
    print(r.stderr)
