"""Wait until mapgo.log grows past the accountant fight or faults."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
before = log.read_text(encoding="utf-8", errors="replace")
deadline = time.time() + 45
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace")
    if text != before or "FAULT" in text or "DONE route" in text:
        print(text)
        pid = Path(r"C:\mud\mapgo.pid")
        print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
        break
    time.sleep(1)
else:
    print("NO NEW STEP")
    print(log.read_text(encoding="utf-8", errors="replace"))
    pid = Path(r"C:\mud\mapgo.pid")
    print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
