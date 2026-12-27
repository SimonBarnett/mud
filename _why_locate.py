import re
from pathlib import Path
import quow_map
import daftjunk_minimap

text = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
block = daftjunk_minimap.room_block(text)
print("BLOCK")
print(block[-500:] if block else "NONE")
quow_map.load()
placed = quow_map.locate(text, block, lambda _t: daftjunk_minimap.arrival_command(block, text))
print("PLACED", placed)
# rooms named willows
for rid, room in quow_map._rooms.items():
    if (room.get("name") or "") == "The Willows":
        print("WILLOW", rid, room["x"], room["y"], quow_map._exits.get(rid))
