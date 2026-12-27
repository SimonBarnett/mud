"""Replay Morpork steps on Quow and print today's Sator rooms. No MUD commands."""
import re
from pathlib import Path

import daftjunk_minimap
import disc_db
import quow_map

quow_map.load()

def short(rid):
    p = quow_map.place_of(rid) if rid else None
    if not p:
        return str(rid)
    exits = sorted(quow_map.compass_exits(rid))
    raw = sorted(quow_map._exits.get(rid, {}))
    return f"{p['name'][:50]} {p['x']},{p['y']} compass={exits} raw={raw}"

print("=== sator rooms ===")
rooms = quow_map.rooms_on_map(1)
near = [r for r in rooms if 990 <= r["x"] <= 1120 and 560 <= r["y"] <= 700]
for r in sorted(near, key=lambda z: (z["y"], z["x"], z["name"])):
    print(short(r["room_id"]))

print("=== replay raw exits from lobby ===")
room = "d5b54f04904f81f73dbec4da0bd5d263b3910d77"
print("start", short(room))
steps = disc_db.load_route("Morpork")
for i, (direction, _note) in enumerate(steps[:70], start=1):
    exits = quow_map._exits.get(room, {})
    nxt = exits.get(direction)
    print(f"{i} {direction} | {short(room)} -> {short(nxt) if nxt else 'MISSING'}")
    if not nxt:
        print("REPLAY STOP")
        break
    room = nxt

print("=== today console rooms around last moves ===")
raw = Path(r"C:\mud\play-console.txt").read_bytes()
# last ~250k chars of decoded tail
text = raw[-400000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
# find last MAPGO-era moves: from the resume northwest
idx = plain.rfind(">> 'northwest'")
chunk = plain[idx:] if idx >= 0 else plain[-30000:]
# print command echoes and room title-ish lines
for line in chunk.splitlines():
    s = line.strip()
    if s.startswith(">> ") or "obvious exit" in s.lower() or s.startswith("You move") or "Sator" in s or "Water Street" in s or "Unreal" in s or "Cham" in s or "Plaza" in s or "northwestern" in s.lower() or "northern edge" in s.lower():
        print(s[:180])

print("=== locate tail ===")
try:
    print(daftjunk_minimap.locate(plain[-80000:]))
except Exception as exc:
    print("locate", type(exc), exc)
