"""Show why Quow placement misses the live room."""
from pathlib import Path

import daftjunk_minimap
import hunt_loop
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
print("DIR", daftjunk_minimap.last_direction(text))
print("BLOCK", " ".join(block.split())[:500])
print("EXITS", sorted(quow_map.printed_exits(block)))
quow_map.load()
print("SEED", quow_map.seed(block))
print("UNIQUE", quow_map.unique_short(block))
placed = quow_map.locate(text, block, daftjunk_minimap.last_direction)
print("QUOW", placed)
print("HERE", quow_map._here)
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
plain = hunt_loop.plain(text[-1500:])
print("TAIL", " ".join(plain[-350:].split()))
