import ctypes
import datetime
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
CreateToolhelp32Snapshot = kernel32.CreateToolhelp32Snapshot
CreateToolhelp32Snapshot.restype = wintypes.HANDLE
Process32FirstW = kernel32.Process32FirstW
Process32NextW = kernel32.Process32NextW
CloseHandle = kernel32.CloseHandle

snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
entry = PROCESSENTRY32W()
entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
procs = []
ok = Process32FirstW(snap, ctypes.byref(entry))
while ok:
    procs.append((entry.th32ProcessID, entry.th32ParentProcessID, entry.szExeFile))
    ok = Process32NextW(snap, ctypes.byref(entry))
CloseHandle(snap)

want = {"disc.exe", "grok.exe", "python.exe", "pythonw.exe", "agent-host.exe", "bob-ear.exe"}
print("now", datetime.datetime.now().strftime("%H:%M:%S"))
by_pid = {p[0]: p for p in procs}
for pid, ppid, name in procs:
    if name.lower() in want or name.lower() == "powershell.exe":
        parent = by_pid.get(ppid)
        pname = parent[2] if parent else "?"
        if name.lower() == "powershell.exe" and pname.lower() not in ("disc.exe", "grok.exe"):
            continue
        print(f"{pid}|parent {ppid} {pname}|{name}")

# command lines via WMI only for grok/python/disc
import subprocess
r = subprocess.run(
    ["wmic", "process", "where",
     "name='grok.exe' or name='python.exe' or name='pythonw.exe' or name='disc.exe' or name='bob-ear.exe'",
     "get", "ProcessId,ParentProcessId,Name,CommandLine", "/FORMAT:LIST"],
    capture_output=True, text=True, errors="replace",
)
print("=== wmic ===")
print(r.stdout)
if r.returncode:
    print("wmic exit", r.returncode, r.stderr)

for label, path in (
    ("live dll", Path(r"C:\mud\disc.dll")),
    ("app dll", Path(r"C:\mud\host\app\disc.dll")),
):
    data = path.read_bytes()
    print(label, "disc-agent.log", b"disc-agent.log" in data, "8 checks", b"agent missing for 8 checks" in data)

mem = ctypes.windll.kernel32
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
print(f"mem load {st.dwMemoryLoad}% availMB {st.ullAvailPhys // (1024*1024)} totalMB {st.ullTotalPhys // (1024*1024)}")
