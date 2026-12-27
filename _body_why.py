"""Print city placement checks for the live Body Street look. No commands."""
from __future__ import annotations

from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
print("CITY TEXT", quow_map.city_text(block)[:300] if hasattr(quow_map, "city_text") else "no city_text")
if hasattr(quow_map, "named_city_map"):
    print("NAMED", quow_map.named_city_map(block))
print("LOCATE", quow_map.locate(text, block, lambda _t: "look"))
