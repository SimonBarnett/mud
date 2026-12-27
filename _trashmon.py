"""Wake when loot cannot find unkept all after the trashloot nickname changes."""
import re
import time
from pathlib import Path

ROOT = Path(r"C:\mud")
CONSOLE = ROOT / "play-console.txt"
ANSI = re.compile(r"\x1b\[[0-9;]*m(?:\d+m)?")
MISS = re.compile(r'Cannot find "unkept all"', re.I)
CHANGE = re.compile(r"as trashloot|trashloot added ", re.I)


def plain(text: str) -> str:
    return ANSI.sub("", text)


def loot_context(lines: list[str], index: int) -> str:
    start = max(0, index - 18)
    window = [plain(line).strip() for line in lines[start : index + 4]]
    got = next((line for line in window if line.lower().startswith("you get ")), "")
    put = next((line for line in window if line.lower().startswith("you put ")), "")
    return " | ".join(part for part in (got, put) if part)


def main() -> None:
    offset = CONSOLE.stat().st_size if CONSOLE.exists() else 0
    armed = True
    pending = ""
    while True:
        if not CONSOLE.exists():
            time.sleep(5)
            continue
        size = CONSOLE.stat().st_size
        if size < offset:
            offset = 0
        if size == offset:
            time.sleep(5)
            continue
        with CONSOLE.open("r", encoding="utf-8", errors="replace") as handle:
            handle.seek(offset)
            chunk = handle.read()
            offset = handle.tell()
        text = pending + chunk
        lines = text.splitlines()
        if text and not text.endswith(("\n", "\r")):
            pending = lines.pop() if lines else text
        else:
            pending = ""
        for index, line in enumerate(lines):
            clean = plain(line)
            if CHANGE.search(clean):
                armed = True
            if armed and MISS.search(clean):
                detail = loot_context(lines, index)
                print(f"ACTION_REQUIRED unkept all after trashloot: {detail}", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    main()
