import ctypes
from ctypes import wintypes
import datetime

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

def start(pid):
    h = kernel32.OpenProcess(0x1000, False, pid)
    if not h:
        return "gone"
    c = FILETIME(); e = FILETIME(); k = FILETIME(); u = FILETIME()
    ok = kernel32.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u))
    kernel32.CloseHandle(h)
    if not ok:
        return "times failed"
    val = (c.dwHighDateTime << 32) | c.dwLowDateTime
    unix = val / 10_000_000 - 11644473600
    return datetime.datetime.fromtimestamp(unix, datetime.UTC).strftime("%H:%M:%S")

for pid, name in ((1720, "disc"), (7904, "powershell-agent"), (10104, "grok-agent"), (9016, "play"), (12336, "spectator"), (13148, "hunt"), (13872, "deploy")):
    print(pid, name, start(pid))
