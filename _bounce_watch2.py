"""Wait for the stable hunt to finish, fault, or stall."""
from __future__ import annotations

import time
from pathlib import Path

LOG = Path(r"C:\mud\mapgo.log")
PID = Path(r"C:\mud\mapgo.pid")
deadline = time.time() + 240
last = ""
last_change = time.time()
while time.time() < deadline:
    text = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    if text != last:
        last = text
        last_change = time.time()
        print(text)
        print("---")
    low = text.lower()
    if any(mark in low for mark in ("done hunt", "fault", "halt")):
        break
    if not PID.exists() and text:
        print("PID gone")
        break
    if time.time() - last_change > 45:
        print("STALL")
        break
    time.sleep(3)
print("FINAL")
print(LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else "missing")
print("PIDFILE", PID.read_text(encoding="utf-8").strip() if PID.exists() else "missing")
