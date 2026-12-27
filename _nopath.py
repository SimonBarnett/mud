"""See why the palace-gate hunt found no path. No commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
fix = daftjunk_minimap.locate(text)
if not fix.get("room_id"):
    fix = daftjunk_minimap.locate(text)
print("FIX", {k: fix.get(k) for k in ("room_id", "name", "x", "y", "map")})
block = daftjunk_minimap.room_block(text)
print("BLOCK")
print(re.sub(r"\x1b\[[0-9;]*m", "", block or "")[-500:])
quow_map.load()
dest = "1c08ecf555038e329c15c07650d1a852907c6e81"
here = fix.get("room_id") or ""
print("PATH", quow_map.shortest_path(here, dest) if here else None)
print("DEST", quow_map.place_of(dest))
