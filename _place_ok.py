"""Confirm Body Street now places. No commands."""
from __future__ import annotations

from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
print("NAMED", quow_map.named_city_map(block))
print("CITY", quow_map.city_place(block, 1))
fix = daftjunk_minimap.locate(text)
if not fix.get("room_id"):
    fix = daftjunk_minimap.locate(text)
print("FIX", fix.get("room_id"), fix.get("name"), fix.get("x"), fix.get("y"))
dest = "1c08ecf555038e329c15c07650d1a852907c6e81"
here = fix.get("room_id") or ""
print("PATH", quow_map.shortest_path(here, dest) if here else None)
