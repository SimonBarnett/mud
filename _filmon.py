"""Watch the vault bottle trip. Prints EVENT_ lines only."""
import time
from pathlib import Path

LOG = Path(r"C:\Users\Administrator\.grok\agent-host\projects\C-mud\terminals")
CONSOLE = Path(r"C:\mud\play-console.txt")
SHELL = Path(r"C:\mud\_filwalk.shell")


def walk_log() -> Path | None:
    if not SHELL.exists():
        return None
    name = SHELL.read_text(encoding="utf-8").strip()
    if not name:
        return None
    path = LOG / f"{name}.txt"
    return path if path.exists() else None


while True:
    console = CONSOLE.read_text(encoding="utf-8", errors="replace")[-4000:] if CONSOLE.exists() else ""
    if "idled out" in console.lower():
        print("EVENT_IDLE", flush=True)
        raise SystemExit(1)
    path = walk_log()
    text = path.read_text(encoding="utf-8", errors="replace") if path else ""
    low = text.lower()
    if "\ndone" in low or low.strip().endswith("done"):
        print("EVENT_ARRIVED", flush=True)
        raise SystemExit(0)
    if "halt " in low:
        print("EVENT_HALT", flush=True)
        raise SystemExit(2)
    if "fault " in low:
        print("EVENT_FAULT", flush=True)
        raise SystemExit(2)
    if "exit_code:" in text:
        print("EVENT_EXIT", flush=True)
        raise SystemExit(0 if "done" in low else 2)
    time.sleep(10)
