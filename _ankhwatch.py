"""Watch the Ankh hunt for a halt, a finish, or a live stall.

A stall is a hunt that stays alive but sends no command for 60 seconds.
Room chatter does not count as progress.
"""
import ctypes
import time
from pathlib import Path

log = Path(r"C:\mud\ankhhunt.log")
pidfile = Path(r"C:\mud\ankhhunt.pid")
cmds = Path(r"C:\mud\cmds.txt")
seen = 0
deadline = time.time() + 3600
idle_limit = 60
last_cmds = cmds.stat().st_size if cmds.exists() else 0
last_cmd_at = time.time()
last_log = log.stat().st_size if log.exists() else 0
last_log_at = time.time()


def hunt_alive(pid: str) -> bool:
    if not pid.isdigit():
        return False
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259


while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if len(text) < seen:
        seen = 0
    chunk = text[seen:]
    seen = len(text)
    for line in chunk.splitlines():
        low = line.lower()
        if low.startswith("halt") or low.startswith("fault") or low.startswith("mapfault") or line == "CIRCUIT DONE":
            print(line, flush=True)
            raise SystemExit(0)
    pid = pidfile.read_text(encoding="utf-8").strip() if pidfile.exists() else ""
    alive = hunt_alive(pid)
    if pid and not alive and "CIRCUIT DONE" not in text and "HALT" not in text:
        print("HUNT EXITED", flush=True)
        raise SystemExit(0)
    now_cmds = cmds.stat().st_size if cmds.exists() else 0
    if now_cmds != last_cmds:
        last_cmds = now_cmds
        last_cmd_at = time.time()
    now_log = log.stat().st_size if log.exists() else 0
    if now_log != last_log:
        last_log = now_log
        last_log_at = time.time()
    idle_for = time.time() - last_cmd_at
    log_idle = time.time() - last_log_at
    if alive and idle_for >= idle_limit and log_idle >= idle_limit:
        print(f"INACTIVE no commands for {int(idle_for)} seconds", flush=True)
        raise SystemExit(0)
    time.sleep(2)
print("WATCH TIMEOUT", flush=True)
