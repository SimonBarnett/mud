"""Recount city_place hits. No commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
block = daftjunk_minimap.room_block(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")) or ""
print("unique", repr(quow_map.unique_short(block, 1)))
want = quow_map.printed_exits(block)
print("want", want, type(want))
low = " ".join(block.lower().split())
hits = []
for room_id, room in quow_map._rooms.items():
    if room["map_id"] != 1 or quow_map.compass_exits(room_id) != want:
        continue
    words = [
        word
        for word in re.findall(r"[a-z']+", room["name"].lower())
        if len(word) >= 5 and word not in quow_map._SHORT_SKIP
    ]
    short = room["name"].lower()
    streets = re.findall(
        r"[a-z']+(?:\s+[a-z']+){0,3}\s+(?:street|way|road|lane|avenue|broadway)",
        short,
    )
    streets += re.findall(r"street of(?:\s+[a-z']+)+", short)
    if streets and not any(street in low for street in streets):
        continue
    if words and all(word in low for word in words):
        hits.append((short, room_id, words, streets))
print("hits", hits)
print("city", repr(quow_map.city_place(block, 1)))
