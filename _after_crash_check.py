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
    if exe.lower() in ("disc.exe", "grok.exe") or (exe.lower() == "powershell.exe" and by.get(ppid, (0, ""))[1].lower() == "disc.exe"):
        print(f"{pid}|parent {ppid}|{exe}")

r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match 'play_session|spectator|_mapgo\\.py route|_morpork\\.py') } | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print("=== writers ===")
print(r.stdout)

for name in ("mapgo.log", "mapgo.pid", "cmds.txt", "play-console.txt", "disc-agent.log", "disc.dll"):
    p = Path(r"C:\mud") / name
    if p.exists():
        st = p.stat()
        print(name, st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).strftime("%H:%M:%S"))
    else:
        print("MISSING", name)

live = Path(r"C:\mud\disc.dll").read_bytes()
print("live agent miss", "agent miss".encode("utf-16le") in live)

print("=== mapgo ===")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
print("=== cmds ===")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-10:]))
print("=== agent log ===")
print(Path(r"C:\mud\disc-agent.log").read_text(encoding="utf-8", errors="replace"))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-2200:].decode("utf-8", "replace")
print("=== console ===")
print(raw)
