"""Ask Quow to place the live Body Street look. No commands."""
from __future__ import annotations

from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
print("BLOCK START", " ".join(block.split())[:180])
print("QUOW", quow_map.locate(text, block, lambda _text: "look"))
# fresh look slice
at = text.rfind(">> 'look'")
fresh = text[at:] if at >= 0 else ""
print("FRESH START", " ".join(fresh.split())[:120])
print("QUOW FRESH", quow_map.locate(text, fresh, lambda _text: "look"))
