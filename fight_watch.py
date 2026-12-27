"""Print a one-line fight status whenever the live log changes.

Run from D:\\mud while play_session.py is connected:
    python fight_watch.py
"""
import time
from pathlib import Path

from spectator import LOG, fight_summary

def main() -> None:
    last = ""
    while True:
        text = LOG.read_text(encoding="utf-8", errors="replace") if Path(LOG).exists() else ""
        summary = fight_summary(text)
        line = summary["fight"]
        if line != last:
            print(line, flush=True)
            last = line
        time.sleep(0.4)

if __name__ == "__main__":
    main()
