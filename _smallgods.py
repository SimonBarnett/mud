"""List people and fights on Street of Small Gods from the console."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", raw)
lines = text.splitlines()

# Walk the log. When a room description mentions Small Gods, collect the
# people line and later consider/clubiai until the next move.
on = False
people = []
fights = []
for i, line in enumerate(lines):
    low = line.lower()
    if "street of small gods" in low or "small gods" in low and "this is" in low:
        on = True
    if line.startswith(">> '") and any(d in line for d in (
        "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest"
    )):
        # next room decides
        pass
    if on and ("standing here" in low or "standing here." in low or low.strip().endswith("here.") or "are standing" in low or "is standing" in low):
        people.append((i, line.strip()[:160]))
    if on and (line.startswith(">> 'consider ") or line.startswith(">> 'clubiai ") or line.startswith("You kill ")):
        fights.append((i, line.strip()[:160]))
    if line.startswith(">> '") and "consider" not in line and "clubiai" not in line and "look" not in line:
        # a movement ends the room; the following description may turn it back on
        if any(line.startswith(f">> '{d}'") for d in (
            "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "up", "down"
        )):
            on = False

print("PEOPLE", len(people))
for row in people[-40:]:
    print(row[0], row[1])
print("FIGHTS", len(fights))
for row in fights[-40:]:
    print(row[0], row[1])
