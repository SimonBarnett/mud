"""Place the Five Ways room and show the room where step 419 failed."""
from pathlib import Path

import daftjunk_minimap
import hunt_loop
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-12000:])
# The fault room is the last east-west room before the remedy look.
parts = plain.split(">> ")
print("RECENT COMMANDS")
for part in parts[-8:]:
    print("CMD", " ".join(part.split())[:180])
fix = daftjunk_minimap.locate(text)
print("MAP", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("name"))
quow_map.load()
print("FIVE WAYS")
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if room.get("map_id") == 1 and ("five ways" in name or "goosegate" in name or "bell tower" in name):
        print(room["x"], room["y"], room["name"], sorted(quow_map._exits.get(room_id, {})))
print("CMDS", Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:])
