import re
from pathlib import Path
import quow_map

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'southwest'")
print(plain[idx:idx+650])
quow_map.load()
# shed room: soake with enter
for rid, exits in quow_map._exits.items():
    room = quow_map._rooms.get(rid) or {}
    if room.get("map_id") != 1:
        continue
    name = room.get("name") or ""
    if "Soake" in name or "shed" in name.lower():
        print(rid, name, exits)
