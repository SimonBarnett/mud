"""Find the Unreal Estate rejoin and a forward path from the current Sator room."""
import re
from pathlib import Path

import disc_db
import quow_map

quow_map.load()

def info(rid):
    p = quow_map.place_of(rid)
    raw = sorted(quow_map._exits.get(rid, {}))
    return f"{p['map']} {p['x']},{p['y']} {p['name'][:70]} | {raw}"

print("=== rooms mentioning unreal or water street near sator ===")
for rid, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if room.get("map_id") != 1:
        continue
    if "unreal" in name or "water street" in name or "sator" in name or "lumpy" in name or "washer" in name:
        if 980 <= room["x"] <= 1200 and 560 <= room["y"] <= 760:
            print(info(rid))

print("=== north from water-street sator room ===")
start = "f2c41e0a91751942a5554df760f1883fa1e670ed"  # 1026,634
room = start
for direction in ("north", "northeast", "east", "north", "northeast"):
    nxt = quow_map._exits.get(room, {}).get(direction)
    print(direction, "from", info(room))
    print("  ->", info(nxt) if nxt else "MISSING")
    if not nxt:
        break
    room = nxt

print("=== east then northeast from current 1054 ===")
cur = "0b9e65004e994ecff333c88776842ff5a0a1ec80"
print("here", info(cur))
east = quow_map._exits.get(cur, {}).get("east")
print("east", info(east) if east else "MISSING")
if east:
    ne = quow_map._exits.get(east, {}).get("northeast")
    print("northeast", info(ne) if ne else "MISSING")
    if ne:
        for d, nxt in sorted(quow_map._exits.get(ne, {}).items()):
            print("  ", d, "->", info(nxt))

print("=== search halt phrase rooms ===")
# room shorts are short; search descriptions if present
print("desc keys", list(next(iter(quow_map._rooms.values())).keys()))

print("=== route 41-90 ===")
steps = disc_db.load_route("Morpork")
for i in range(40, 100):
    d, note = steps[i]
    print(f"{i+1} {d} | {note[:100]}")

print("=== console step 38 exits ===")
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-250000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
idx = plain.rfind("just east of the")
print(plain[idx:idx+700] if idx >= 0 else "missing step 38 room")

print("=== historical brush ===")
full = Path(r"C:\mud\play-console.txt").read_bytes()
# search last occurrence
needle = b"brush their corners"
pos = full.rfind(needle)
print("brush pos", pos, "file", len(full))
if pos >= 0:
    snippet = full[max(0, pos-1500):pos+800].decode("utf-8", errors="replace")
    snippet = re.sub(r"\x1b\[[0-9;]*m", "", snippet)
    print(snippet)
