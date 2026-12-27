"""Name the Quow room at the live stamp and the current console room."""
from pathlib import Path

import daftjunk_minimap
import hunt_loop
import quow_map

quow_map.load()
for room_id, room in quow_map._rooms.items():
    if room["map_id"] == 1 and room["x"] == 1236 and room["y"] == 774:
        print("STAMP", room_id, room["name"], sorted(quow_map._exits.get(room_id, {})))
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-3000:])
at = plain.lower().rfind("obvious exit")
print("ROOM", " ".join(plain[max(0, at - 280) : at + 80].split()))
print("BLOCK", len(daftjunk_minimap.room_block(text)))
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-2:])
