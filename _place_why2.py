"""Trace Quow placement for the live Body Street look. No commands."""
from __future__ import annotations

from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
print("named", quow_map.named_city_map(block))
print("unique", quow_map.unique_short(block, 1))
print("unique any", quow_map.unique_short(block))
print("city", quow_map.city_place(block, 1))
print("seed", quow_map.seed(block))
print("locate", quow_map.locate(text, block, lambda _t: "look"))
print("short hits")
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") == 1 and (room.get("name") or "").lower() == "body street":
        print(room.get("x"), room.get("y"), room_id, quow_map._exits.get(room_id), "agree", quow_map.exits_agree(room_id, block))
