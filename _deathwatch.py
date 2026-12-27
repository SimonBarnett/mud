import ctypes
import datetime
import time
from ctypes import wintypes
from pathlib import Path

LOG = Path(r"C:\mud\agent-deathwatch.log")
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

def snap():
    handle = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    entry = PROCESSENTRY32W()
    entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
    rows = []
    ok = kernel32.Process32FirstW(handle, ctypes.byref(entry))
    while ok:
        rows.append((int(entry.th32ProcessID), int(entry.th32ParentProcessID), entry.szExeFile))
        ok = kernel32.Process32NextW(handle, ctypes.byref(entry))
    kernel32.CloseHandle(handle)
    return rows

def log(msg):
    line = datetime.datetime.now().strftime("%H:%M:%S") + " " + msg
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")

def agent_tree(rows):
    discs = [pid for pid, ppid, exe in rows if exe.lower() == "disc.exe"]
    by = {pid: (ppid, exe) for pid, ppid, exe in rows}
    groks = []
    nodes = []
    shells = []
    for pid, ppid, exe in rows:
        low = exe.lower()
        cur = pid
        under = False
        for _ in range(8):
            parent = by.get(cur, (0, ""))[0]
            if parent in discs:
                under = True
                break
            if parent == 0 or parent == cur or parent not in by:
                break
            cur = parent
        if not under:
            continue
        if low == "grok.exe":
            groks.append(pid)
        elif low == "node.exe":
            nodes.append(pid)
        elif low == "powershell.exe":
            shells.append(pid)
    return discs, shells, groks, nodes

LOG.write_text("", encoding="utf-8")
log("watch start")
prev = None
end = time.time() + 480
while time.time() < end:
    rows = snap()
    discs, shells, groks, nodes = agent_tree(rows)
    state = (tuple(discs), tuple(shells), tuple(groks), tuple(nodes))
    if state != prev:
        log(f"disc={discs} ps={shells} grok={groks} node={nodes}")
        prev = state
    if not groks:
        log("GROK_GONE")
    time.sleep(1)
log("watch end")
