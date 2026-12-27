"""Wait until the resumed hunt passes step 42 or faults."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
pid = Path(r"C:\mud\mapgo.pid")
deadline = time.time() + 90
last = ""
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if text != last:
        print(text)
        print("--- pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
        last = text
    low = text.lower()
    if "fault" in low or "halt" in low or "done route" in low:
        break
    if "\n42 northeast" in text or text.startswith("42 northeast"):
        # give the step a moment to finish or fault
        time.sleep(4)
        text = log.read_text(encoding="utf-8", errors="replace")
        print(text)
        print("--- pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
        break
    time.sleep(1)
else:
    print("TIMEOUT")
    print(log.read_text(encoding="utf-8", errors="replace") if log.exists() else "no log")
    print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
