"""Match the live Vagabond room and time a spectator event."""
import time
from pathlib import Path

import quow_map

quow_map.load()
print("ZEPHIRE 1096 956")
for room_id, room in quow_map._rooms.items():
    if room["map_id"] == 1 and room["x"] == 1096 and room["y"] == 956:
        print(room["name"], sorted(quow_map._exits.get(room_id, {})))
print("VAGABOND four exits")
for room_id, room in quow_map._rooms.items():
    if room["map_id"] != 1:
        continue
    name = room["name"] or ""
    if "Vagabond" not in name:
        continue
    exits = sorted(quow_map._exits.get(room_id, {}))
    if set(exits) >= {"n", "e", "w", "sw"} or "bad place" in name.lower():
        print(room["x"], room["y"], name, exits)

t0 = time.perf_counter()
import urllib.request
# raw events timing is done by the caller separately
print("IMPORT", round(time.perf_counter() - t0, 3))
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-2:])
