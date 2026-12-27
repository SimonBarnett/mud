"""Debug city_place for the live Body Street look. No commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
want = quow_map.printed_exits(block)
low = " ".join(block.lower().split())
print("WANT", want)
print("HAS BODY", "body street" in low)
hits = []
for room_id, room in quow_map._rooms.items():
    if room["map_id"] != 1 or quow_map.compass_exits(room_id) != want:
        continue
    short = room["name"].lower()
    streets = re.findall(
        r"[a-z']+(?:\s+[a-z']+){0,3}\s+(?:street|way|road|lane|avenue|broadway)",
        short,
    )
    words = [
        word
        for word in re.findall(r"[a-z']+", short)
        if len(word) >= 5 and word not in quow_map._SHORT_SKIP
    ]
    street_ok = (not streets) or any(street in low for street in streets)
    words_ok = (not words) or all(word in low for word in words)
    if street_ok and words_ok:
        hits.append((room.get("x"), room.get("y"), short, room_id))
print("HITS", hits)
print("CITY", quow_map.city_place(block, 1))
