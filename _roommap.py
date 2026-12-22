"""Keep saving mini maps and street names while the console grows.

Reads play-console.txt only. Sends no Discworld commands.
"""
import time
from pathlib import Path

import room_map

LOG = Path(r"C:\mud\room-map.log")


def log(line: str) -> None:
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def main() -> None:
    LOG.write_text("", encoding="utf-8")
    state = room_map.HarvestState()
    last = -1
    while True:
        try:
            size = room_map.CONSOLE.stat().st_size
            if size != last:
                rooms, inserted = state.poll()
                last = size
                if inserted:
                    log(f"saved {inserted} new, {rooms} rooms in new console text")
        except Exception as err:
            log(f"FAULT {err}")
        time.sleep(3)


if __name__ == "__main__":
    main()
