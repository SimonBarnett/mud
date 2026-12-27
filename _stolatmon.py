"""Watch the Sto Lat street survey. Print DONE, FAULT, or ACTION_REQUIRED."""
import sys
import time
from pathlib import Path

LOG = Path(r"C:\mud\stolat-survey.log")
CONSOLE = Path(r"C:\mud\play-console.txt")
PIDFILE = Path(r"C:\mud\stolat-survey.pid")


def alive(pid: int) -> bool:
    try:
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(handle)
        return code.value == 259
    except Exception:
        return False


def tail_text(path: Path, limit: int = 4000) -> str:
    if not path.exists():
        return ""
    data = path.read_bytes()
    return data[-limit:].decode("utf-8", errors="replace")


def main() -> None:
    pid = int(sys.argv[1]) if len(sys.argv) > 1 else int(PIDFILE.read_text(encoding="utf-8").strip())
    last_progress = time.time()
    last_len = 0
    while True:
        log = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
        if len(log) != last_len:
            last_len = len(log)
            last_progress = time.time()
        low = log.lower()
        console = tail_text(CONSOLE, 8000).lower()
        if "you idled out" in console:
            print("FAULT idled out", flush=True)
            raise SystemExit(2)
        if "you die" in console or "disembodied" in console:
            print("FAULT died", flush=True)
            raise SystemExit(2)
        if "\nfault" in low or low.startswith("fault") or "\nFAULT" in log:
            line = [row for row in log.splitlines() if row.startswith("FAULT")]
            print(line[-1] if line else "FAULT survey", flush=True)
            raise SystemExit(2)
        if log.strip().endswith("DONE"):
            print("DONE", flush=True)
            raise SystemExit(0)
        if not alive(pid):
            if log.strip().endswith("DONE"):
                print("DONE", flush=True)
                raise SystemExit(0)
            print("FAULT survey process exited", flush=True)
            raise SystemExit(2)
        if time.time() - last_progress > 180:
            print("ACTION_REQUIRED survey log stalled", flush=True)
            last_progress = time.time()
        time.sleep(5)


if __name__ == "__main__":
    main()
