"""Save every compass command in this session's console as a route."""
import re

import disc_db

DIRS = {
    "north", "south", "east", "west",
    "northeast", "northwest", "southeast", "southwest",
}
ANSI = re.compile(r"\x1b\[[0-9;]*m")
CMD = re.compile(r">> '([a-z]+)'")


def plain(text: str) -> str:
    return ANSI.sub("", text)


def note_after(lines: list[str], start: int) -> str:
    blob = " ".join(lines[start:start + 12])
    blob = " ".join(blob.split())
    for sentence in re.split(r"[.]", blob):
        low = sentence.lower()
        if any(word in low for word in ("street", "gate", "place", "road", "shop", "store", "pitts", "scours")):
            return sentence.strip()[:160]
    return ""


def main() -> None:
    text = plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
    lines = text.splitlines()
    steps: list[tuple[str, str]] = []
    for index, line in enumerate(lines):
        match = CMD.search(line)
        if not match:
            continue
        direction = match.group(1)
        if direction not in DIRS:
            continue
        steps.append((direction, note_after(lines, index + 1)))
    disc_db.save_route(
        "all-directions",
        steps,
        "Every compass step from this play-console, in order.",
        "all directions",
        "Recorded from play-console.txt. Includes backtracks. Do not treat it as a clean hunt.",
    )
    print("COUNT", len(steps), flush=True)
    for number, (direction, note) in enumerate(steps[-12:], start=len(steps) - 11):
        print(f"{number} {direction} {note}", flush=True)


if __name__ == "__main__":
    main()
