import ctypes
import datetime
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
print("now", datetime.datetime.now().strftime("%H:%M:%S"))
ok = kernel32.Process32FirstW(snap, ctypes.byref(entry))
while ok:
    if entry.szExeFile.lower() in ("disc.exe", "grok.exe") and entry.th32ProcessID in (13840, 1200, 15436):
        print(entry.th32ProcessID, entry.szExeFile, "parent", entry.th32ParentProcessID)
    ok = kernel32.Process32NextW(snap, ctypes.byref(entry))
kernel32.CloseHandle(snap)
print("1200 alive check done")
