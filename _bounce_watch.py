"""Watch the resumed stable hunt until it leaves the gravel bounce or stops."""
from __future__ import annotations

import time
from pathlib import Path

LOG = Path(r"C:\mud\mapgo.log")
deadline = time.time() + 90
last = ""
while time.time() < deadline:
    text = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    if text != last:
        print(text)
        print("---")
        last = text
    low = text.lower()
    if any(mark in low for mark in ("done hunt", "fault", "halt")):
        break
    # Left the three-room gravel bounce if a direction other than
    # southwest/northeast appears after the hunt starts moving.
    steps = [line.split()[-1] for line in text.splitlines() if line[:1].isdigit()]
    if len(steps) >= 6 and any(step not in {"southwest", "northeast"} for step in steps):
        # Keep watching a bit so a later fault is visible, unless already past 8 mixed steps.
        if len(steps) >= 10:
            break
    time.sleep(2)
else:
    print("WATCH timeout")
print("FINAL")
print(LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else "missing")
