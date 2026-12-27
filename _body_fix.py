"""See why Body Street has no Quow room id. No commands."""
from __future__ import annotations

from pathlib import Path

import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text) or ""
print("BLOCKLEN", len(block))
print("PRINTED", quow_map.printed_exits(block))
room = "6b4ff2912d057bdd0e9fa313ae45fac07888d884"
print("CAND", quow_map.place_of(room), quow_map._exits.get(room))
print("AGREE", quow_map.exits_agree(room, block))
print("STREET", quow_map.street_fits(room, block))
print("FOLLOW", quow_map.follow_fits(room, block))
fix = daftjunk_minimap.locate(text)
print("MINI", fix)
# quow locate signature
import inspect
print("SIG", inspect.signature(quow_map.locate))
