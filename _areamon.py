"""Wake only when the area hunt stops, faults, finishes, or the session drops."""
import ctypes
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
LOG = ROOT / "areahunt.log"
CONSOLE = ROOT / "play-console.txt"
PID = int(sys.argv[1])
SEEN = set()


def alive(pid: int) -> bool:
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259


def tail(path: Path, n: int) -> str:
    if not path.exists():
        return ""
    return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-n:])


while True:
    log = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    console = tail(CONSOLE, 25).lower()
    for line in log.splitlines():
        line = line.strip()
        if line.startswith("FAULT") or line.startswith("HALT") or line == "DONE":
            if line not in SEEN:
                SEEN.add(line)
                print(line, flush=True)
                raise SystemExit(0 if line == "DONE" else 2)
    if "traceback" in log.lower() and "Traceback" not in SEEN:
        print("FAULT traceback", flush=True)
        raise SystemExit(2)
    if "idled out" in console:
        print("FAULT idled out", flush=True)
        raise SystemExit(2)
    if "disembodied" in console or "you are dead" in console:
        print("FAULT dead", flush=True)
        raise SystemExit(2)
    if not alive(PID):
        if "DONE" in [line.strip() for line in log.splitlines()]:
            print("DONE", flush=True)
            raise SystemExit(0)
        end = " | ".join(log.splitlines()[-6:])
        print(f"FAULT hunt exited {end}", flush=True)
        raise SystemExit(2)
    time.sleep(5)
