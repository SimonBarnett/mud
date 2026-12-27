"""Wait until the resumed hunt moves or faults."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
deadline = time.time() + 45
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if "FAULT" in text or "HALT" in text or "\n569 " in text:
        print(text)
        pid = Path(r"C:\mud\mapgo.pid")
        print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
        break
    time.sleep(0.4)
else:
    print("TIMEOUT")
    print(log.read_text(encoding="utf-8", errors="replace") if log.exists() else "no log")
    print("cmds")
    print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
    pid = Path(r"C:\mud\mapgo.pid")
    print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
