"""Show the latest room text. No commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
print("BLOCK")
print(h.plain(block)[-700:])
plain = h.plain(text)
at = plain.rfind("obvious exit")
print("LAST EXITS CONTEXT")
print(plain[max(0, at - 500) : at + 180])
