"""Wait until the restarted hunt moves, faults, or needs a door."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
deadline = time.time() + 40
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if any(mark in text for mark in ("FAULT", "HALT", "\n1 ", "DONE")):
        print(text)
        break
    time.sleep(0.4)
else:
    print("TIMEOUT")
    print(log.read_text(encoding="utf-8", errors="replace") if log.exists() else "no log")
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
print("--- console ---")
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-1500:].decode("utf-8", errors="replace")
print(raw)
pid = Path(r"C:\mud\mapgo.pid")
print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
