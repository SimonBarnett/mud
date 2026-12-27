"""Watch the vault hunt log. Prints EVENT_ lines only."""
import time
from pathlib import Path

LOG = Path(r"C:\Users\Administrator\.grok\agent-host\projects\C-mud\terminals\314209.txt")
CONSOLE = Path(r"C:\mud\play-console.txt")
seen = ""

while True:
    text = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    console = CONSOLE.read_text(encoding="utf-8", errors="replace")[-4000:] if CONSOLE.exists() else ""
    low = text.lower()
    if "idled out" in console.lower():
        print("EVENT_IDLE", flush=True)
        raise SystemExit(1)
    if "ironroom" in low:
        print("EVENT_ARRIVED", flush=True)
        raise SystemExit(0)
    if "halt " in low or "\nhalt" in low:
        print("EVENT_HALT", flush=True)
        raise SystemExit(2)
    if "fault " in low:
        print("EVENT_FAULT", flush=True)
        raise SystemExit(2)
    if "exit_code:" in text:
        print("EVENT_EXIT", flush=True)
        raise SystemExit(0 if "ironroom" in low else 2)
    time.sleep(15)
