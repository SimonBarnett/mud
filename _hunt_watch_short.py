"""Confirm the palace-gate hunt is walking. No commands."""
from __future__ import annotations

import time
from pathlib import Path

log = Path(r"C:\mud\mapgo.log")
deadline = time.time() + 30
last = ""
while time.time() < deadline:
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    if text != last:
        print(text)
        print("---")
        last = text
    low = text.lower()
    if "done hunt" in low or "fault" in low or "halt" in low:
        break
    if sum(1 for line in text.splitlines() if line[:1].isdigit()) >= 2:
        break
    time.sleep(2)
print("FINAL")
print(log.read_text(encoding="utf-8", errors="replace") if log.exists() else "missing")
print("PID", Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip() if Path(r"C:\mud\mapgo.pid").exists() else "missing")
