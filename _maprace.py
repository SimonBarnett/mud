"""Replay spectator locate calls across the latest northeast move."""
from pathlib import Path

import daftjunk_minimap as m
import hunt_loop
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
# Start from the lobby look, then apply the console through the move.
plain = hunt_loop.plain(text)
at = plain.rfind(">> 'northeast'")
before = text[: text.rfind(">> 'northeast'")] if ">> 'northeast'" in text else text
# Use character offsets on the raw file around the last northeast.
raw_at = text.rfind(">> 'northeast'")
print("raw_at", raw_at, "plain_at", at)

quow_map._here["room_id"] = ""
quow_map._here["block"] = ""
quow_map._here["move"] = ""
m._fix["x"] = None
m._fix["room_id"] = ""
m._fix["image"] = ""

# Locate on the console as it stood just before the move, then after each later slice.
cuts = [raw_at, raw_at + 20, raw_at + 80, raw_at + 200, raw_at + 400, len(text)]
for cut in cuts:
    chunk = text[:cut]
    block = m.room_block(chunk)
    fix = m.locate(chunk)
    brief = " ".join(block.split())[:90]
    print(cut, fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"), "DIR", m.last_direction(chunk))
    print(" ", brief)
