import ctypes
from ctypes import wintypes
import datetime

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

OpenProcess = kernel32.OpenProcess
OpenProcess.restype = wintypes.HANDLE
GetProcessTimes = kernel32.GetProcessTimes
CloseHandle = kernel32.CloseHandle

def start(pid):
    h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not h:
        return "open failed"
    c = FILETIME(); e = FILETIME(); k = FILETIME(); u = FILETIME()
    ok = GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u))
    CloseHandle(h)
    if not ok:
        return "times failed"
    val = (c.dwHighDateTime << 32) | c.dwLowDateTime
    # FILETIME is 100ns since 1601
    unix = val / 10_000_000 - 11644473600
    return datetime.datetime.utcfromtimestamp(unix).strftime("%H:%M:%S")

for pid, name in (
    (12260, "disc"),
    (7684, "powershell"),
    (11760, "grok-agent"),
    (9016, "play_session"),
    (12336, "spectator"),
    (13148, "hunt"),
    (15436, "grok-other"),
    (14304, "bob-ear"),
):
    print(pid, name, start(pid))
