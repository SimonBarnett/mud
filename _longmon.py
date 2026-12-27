"""Wake only when the long hunt stops, faults, or the session drops."""
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
LOG = ROOT / "longhunt.log"
CONSOLE = ROOT / "play-console.txt"
PID = int(sys.argv[1])
SEEN = set()
MARKS = (
    "FAULT",
    "HALT",
    "CIRCUIT DONE",
    "Traceback",
    "SOLD",
    "idled out",
    "disembodied",
    "You are dead",
    "You have died",
)


def alive(pid: int) -> bool:
    import ctypes

    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259


def tail(path: Path, n: int = 40) -> str:
    if not path.exists():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    return "\n".join(text.splitlines()[-n:])


while True:
    blob = tail(LOG, 80) + "\n" + tail(CONSOLE, 30)
    for mark in MARKS:
        if mark.lower() in blob.lower() and mark not in SEEN:
            # SOLD can repeat at each store. Report each new log line once.
            if mark == "SOLD":
                lines = [line for line in tail(LOG, 80).splitlines() if "SOLD" in line]
                key = f"SOLD {len(lines)}"
                if key not in SEEN and lines:
                    SEEN.add(key)
                    print(f"SOLD {lines[-1]}", flush=True)
                continue
            SEEN.add(mark)
            print(mark, flush=True)
            if mark != "SOLD":
                raise SystemExit(0 if mark == "CIRCUIT DONE" else 2)
    if not alive(PID):
        end = tail(LOG, 8).replace("\n", " | ")
        print(f"FAULT hunt exited {end}", flush=True)
        raise SystemExit(2)
    time.sleep(20)
