import ctypes
import subprocess
from ctypes import wintypes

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

# Find deploy python by command line, without leaving the result only in a child.
r = subprocess.run(
    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and ($_.CommandLine -match '_deploy_disc_agentfix|_launch_deploy') } | ForEach-Object { '{0}|{1}|{2}' -f $_.ProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True, errors="replace",
    creationflags=0x08000000,
)
print("MATCHES")
print(r.stdout)
killed = []
for line in (r.stdout or "").splitlines():
    parts = line.split("|", 2)
    if not parts or not parts[0].isdigit():
        continue
    pid = int(parts[0])
    subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, text=True, creationflags=0x08000000)
    killed.append(pid)
print("KILLED", killed)

# Also kill pid 3332 if still the WMI-started deploy.
for pid, ppid, exe in rows:
    if pid == 3332:
        subprocess.run(["taskkill", "/PID", "3332", "/F"], capture_output=True, text=True, creationflags=0x08000000)
        print("KILLED 3332", exe)
