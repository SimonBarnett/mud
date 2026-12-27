"""Poll locate the way spectator does, from the lobby through the gate."""
from pathlib import Path

import daftjunk_minimap as m
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
start = text.rfind(">> 'l'")
# Use the lobby look that precedes the northeast move.
move = text.rfind(">> 'northeast'")
start = text.rfind(">> 'l'", 0, move)
print("start", start, "move", move, "end", len(text))

quow_map._here.update(room_id="", block="", move="")
m._fix.update(map="", x=None, y=None, room="", room_id="", image="", name="")

prev = None
for cut in range(start, len(text) + 1, 40):
    chunk = text[:cut]
    fix = m.locate(chunk)
    key = (fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"), quow_map._here.get("move"))
    if key != prev:
        block = " ".join(m.room_block(chunk).split())[:100]
        print(cut, key, "DIR", m.last_direction(chunk))
        print(" ", block)
        prev = key
fix = m.locate(text)
print("FINAL", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
print("STAMP", m.stamp(text))
