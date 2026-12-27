"""See whether the map room block matches the block Quow replay stored."""
from pathlib import Path

import daftjunk_minimap
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
placed = quow_map.locate(text, block, daftjunk_minimap.last_direction)
here = quow_map._here
print("EQUAL", block == here.get("block"))
print("BLOCK_LEN", len(block), "HERE_LEN", len(here.get("block") or ""))
print("BLOCK_END", repr(block[-80:]))
print("HERE_END", repr((here.get("block") or "")[-80:]))
print("PLACED", placed)
print("ROOM", quow_map._rooms.get(here.get("room_id"), {}))
