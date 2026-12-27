"""Place the live room after the Quow map fix."""
from pathlib import Path

import daftjunk_minimap
import hunt_loop
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
print("DIR", daftjunk_minimap.last_direction(text), "BLOCK", len(block))
print("ROOM", " ".join(block.split())[:220])
placed = quow_map.locate(text, block, daftjunk_minimap.last_direction)
print("QUOW", None if not placed else (placed["map"], placed["x"], placed["y"], placed["name"]))
fix = daftjunk_minimap.locate(text)
print("FIX", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
plain = hunt_loop.plain(text[-800:])
print("TAIL", " ".join(plain[-220:].split()))
