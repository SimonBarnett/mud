"""Replay the unused Morpork suffix from the Unreal Estate rejoin room."""
import disc_db
import quow_map

quow_map.load()

SHORT = {
    "north": "n", "south": "s", "east": "e", "west": "w",
    "northeast": "ne", "northwest": "nw", "southeast": "se", "southwest": "sw",
    "up": "u", "down": "d",
}

def info(rid):
    room = quow_map._rooms.get(rid)
    if not room:
        return str(rid)
    return f"{room['x']},{room['y']} {room['name'][:64]}"

def find(x, y, part):
    hits = [
        rid for rid, room in quow_map._rooms.items()
        if room["map_id"] == 1 and room["x"] == x and room["y"] == y and part.lower() in room["name"].lower()
    ]
    if len(hits) != 1:
        raise SystemExit(f"room {x},{y} {part} hits {hits}")
    return hits[0]

rejoin = find(1082, 620, "Unreal Estate")
print("rejoin", info(rejoin), sorted(quow_map._exits.get(rejoin, {})))

# proposed replacement
here = find(1054, 634, "northern edge")
room = here
for direction in ("east", "northeast"):
    nxt = quow_map._exits.get(room, {}).get(SHORT[direction])
    print("proposed", direction, info(room), "->", info(nxt) if nxt else "MISSING")
    room = nxt
print("lands on rejoin", room == rejoin)

steps = disc_db.load_route("Morpork")
room = rejoin
bad = 0
for i in range(42, len(steps)):
    direction, _note = steps[i]
    key = SHORT.get(direction, direction)
    nxt = quow_map._exits.get(room, {}).get(key)
    if not nxt:
        print(f"FAIL step {i+1} {direction} at {info(room)} exits {sorted(quow_map._exits.get(room, {}))}")
        bad += 1
        if bad >= 8:
            break
        continue
    if i < 110 or i > len(steps) - 8:
        print(f"{i+1} {direction} {info(room)} -> {info(nxt)}")
    room = nxt
print("end", info(room), "bad", bad)

print("=== combined route ===")
combined = disc_db.load_route("Ankh-Morpork")
print("combined", len(combined), "morpork", len(steps))
if combined:
    # find morpork step 41 inside combined
    tail = combined[-len(steps):]
    print("tail matches morpork", tail == steps)
    print("combined 672-676", combined[671:676] if len(combined) > 676 else "short")
