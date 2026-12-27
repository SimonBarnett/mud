"""Wait until the hunt leaves the mother fight or faults."""
import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
before = log.read_text(encoding="utf-8", errors="replace")
deadline = time.time() + 40
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace")
    if text != before or "FAULT" in text or "DONE" in text:
        print(text[-400:])
        break
    time.sleep(0.5)
else:
    print("NO NEW STEP")
    print(log.read_text(encoding="utf-8", errors="replace")[-300:])
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
pid = Path(r"C:\mud\mapgo.pid")
print("pid", pid.read_text(encoding="utf-8").strip() if pid.exists() else "missing")
