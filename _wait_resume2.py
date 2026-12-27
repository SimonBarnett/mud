"""Wait for the resumed hunt to walk or fault."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
deadline = time.time() + 40
before = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if text != before or "FAULT" in text or "402" in text:
        print(text)
        break
    time.sleep(0.5)
else:
    print("NO STEP")
    print(log.read_text(encoding="utf-8", errors="replace"))
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-12:]))
pid = Path(r"C:\mud\mapgo.pid")
print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
