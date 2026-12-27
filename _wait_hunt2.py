"""Confirm the hunt keeps walking after the first step."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
deadline = time.time() + 25
before = log.read_text(encoding="utf-8", errors="replace")
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace")
    if "FAULT" in text or "DONE" in text or text.count("\n") > before.count("\n") + 1:
        print(text)
        break
    time.sleep(0.5)
else:
    print(log.read_text(encoding="utf-8", errors="replace"))
pid = Path(r"C:\mud\mapgo.pid")
print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
