"""Stop the Morpork hunt inside the Filigree general store, after its sale and before it leaves."""
import ctypes
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
LOG = ROOT / "morpork.log"
PID = int((ROOT / "morpork.pid").read_text(encoding="utf-8").strip())


def alive(pid: int) -> bool:
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259


def kill(pid: int) -> None:
    handle = ctypes.windll.kernel32.OpenProcess(0x0001, False, pid)
    if handle:
        ctypes.windll.kernel32.TerminateProcess(handle, 1)
        ctypes.windll.kernel32.CloseHandle(handle)


while alive(PID):
    lines = LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    if any(line.startswith("FAULT") or line.startswith("HALT") or line == "CIRCUIT DONE" for line in lines):
        print("HUNT ENDED BEFORE FILIGREE STOP", flush=True)
        print("\n".join(lines[-5:]), flush=True)
        raise SystemExit(2)
    entered = next((i for i, line in enumerate(lines) if line.startswith("716 south")), None)
    if entered is not None:
        after = lines[entered + 1 :]
        sold = any(line == "SOLD" for line in after)
        left = any(line.startswith("717 ") for line in after)
        if left:
            print("LEFT STORE BEFORE STOP", flush=True)
            raise SystemExit(2)
        if sold:
            kill(PID)
            print("STOPPED IN FILIGREE STORE", flush=True)
            print("\n".join(lines[-6:]), flush=True)
            raise SystemExit(0)
    time.sleep(0.2)

print("HUNT EXITED", flush=True)
print("\n".join(LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-6:]), flush=True)
raise SystemExit(2)
