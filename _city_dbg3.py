"""Show the live block exits and Body Street candidate. No commands."""
from __future__ import annotations

from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
low = " ".join(block.lower().split())
print("EXITS", quow_map.printed_exits(block))
print("BODY", "body street" in low)
print("HEAD", low[:220])
room = "6b4ff2912d057bdd0e9fa313ae45fac07888d884"
print("COMPASS", quow_map.compass_exits(room))
print("EQUAL", quow_map.compass_exits(room) == quow_map.printed_exits(block))
print("TAIL", low[-220:])
