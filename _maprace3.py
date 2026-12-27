"""Replay recent console growth and report the final spectator-style fix."""
from pathlib import Path

import daftjunk_minimap as m
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
# Spectator has been locating since restart. Replay the last stretch in order.
start = max(0, len(text) - 120000)
quow_map._here.update(room_id="", block="", move="")
m._fix.update(map="", x=None, y=None, room="", room_id="", image="", name="")

prev = None
cut = start
while cut < len(text):
    cut = min(len(text), cut + 120)
    chunk = text[:cut]
    try:
        fix = m.locate(chunk)
    except Exception as exc:
        print("ERR", cut, type(exc).__name__, exc)
        break
    key = (fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
    if key != prev:
        print(cut, key, "DIR", m.last_direction(chunk), "HERE", quow_map._here.get("room_id"), quow_map._here.get("move"))
        prev = key
print("END", m.stamp(text), quow_map._here.get("move"))
print("BLOCK", " ".join(m.room_block(text).split())[:160])
