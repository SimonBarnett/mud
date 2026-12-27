"""Wait until the resumed hunt logs a step or faults."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
pid = Path(r"C:\mud\mapgo.pid")
deadline = time.time() + 50
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if "FAULT" in text or "HALT" in text or "\n402 " in text or text.startswith("402 "):
        print(text)
        print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
        break
    time.sleep(0.5)
else:
    print("TIMEOUT")
    print(log.read_text(encoding="utf-8", errors="replace") if log.exists() else "no log")
    print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
    print("cmds")
    print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
