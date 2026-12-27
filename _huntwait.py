"""Wait until the resumed hunt logs its first step or a fault."""
import time
from pathlib import Path

log = Path(r"C:\mud\morpork.log")
pid = Path(r"C:\mud\morpork.pid")
deadline = time.time() + 25
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    lines = text.splitlines()
    if any(line.startswith("FAULT") or line.startswith("HALT") or " southwest " in line or line.endswith(" southwest ok") or "skip" in line for line in lines):
        print("PID", pid.read_text(encoding="utf-8", errors="replace").strip() if pid.exists() else "")
        print("\n".join(lines[-8:]))
        break
    time.sleep(0.5)
else:
    print("PID", pid.read_text(encoding="utf-8", errors="replace").strip() if pid.exists() else "")
    print(log.read_text(encoding="utf-8", errors="replace") if log.exists() else "no log")
    raise SystemExit("hunt did not step")
