import re
from pathlib import Path
import quow_map

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'spw'")
print("LAST SPW", idx)
print(plain[idx:idx+500])
print("---MOVES AFTER SPW---")
chunk = plain[idx:]
for m in re.finditer(r">> '(east|north|south|west|look|spw)'", chunk):
    print(m.group(0), "at", m.start())

quow_map.load()
print("--- 8 exit plaza rooms ---")
for rid, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    name = room.get("name") or ""
    if "Plaza of Broken Moons" not in name:
        continue
    exits = quow_map._exits.get(rid) or {}
    if len(exits) >= 7:
        print(rid, room["x"], room["y"], name, sorted(exits))
