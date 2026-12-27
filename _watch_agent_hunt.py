import ctypes
import datetime
import subprocess
from ctypes import wintypes
from pathlib import Path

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
        return "?"
    val = (c.dwHighDateTime << 32) | c.dwLowDateTime
    unix = val / 10_000_000 - 11644473600
    return datetime.datetime.fromtimestamp(unix, datetime.UTC).strftime("%H:%M:%S")

print("now", datetime.datetime.now().strftime("%H:%M:%S"))
print("grok11012", start(11012), "node7664", start(7664), "hunt11652", start(11652), "disc15032", start(15032))
print("agentlog tail")
print("\n".join(Path(r"C:\mud\disc-agent.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:]))
print("mapgo", datetime.datetime.fromtimestamp(Path(r"C:\mud\mapgo.log").stat().st_mtime).strftime("%H:%M:%S"))
print("\n".join(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:]))
print("cmds", datetime.datetime.fromtimestamp(Path(r"C:\mud\cmds.txt").stat().st_mtime).strftime("%H:%M:%S"))
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-4:]))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-700:].decode("utf-8", "replace")
print(raw)
