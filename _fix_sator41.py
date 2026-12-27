"""Rejoin Morpork from the northern edge of Sator Square. Sends no commands."""
import disc_db
import quow_map

quow_map.load()

SHORT = {
    "north": "n", "south": "s", "east": "e", "west": "w",
    "northeast": "ne", "northwest": "nw", "southeast": "se", "southwest": "sw",
}


def find(x, y, part):
    hits = [
        rid
        for rid, room in quow_map._rooms.items()
        if room["map_id"] == 1
        and room["x"] == x
        and room["y"] == y
        and part.lower() in room["name"].lower()
    ]
    if len(hits) != 1:
        raise SystemExit(f"room {x},{y} {part} hits {len(hits)}")
    return hits[0]


def replay(steps, start_room, first_step):
    room = start_room
    for i in range(first_step - 1, len(steps)):
        direction = steps[i][0]
        nxt = quow_map._exits.get(room, {}).get(SHORT.get(direction, direction))
        if not nxt:
            raise SystemExit(f"replay fail step {i+1} {direction} at {room}")
        room = nxt
    return room


steps = disc_db.load_route("Morpork")
if len(steps) != 736:
    raise SystemExit(f"unexpected length {len(steps)}")
if steps[39][0] != "east" or steps[40][0] != "north" or steps[41][0] != "northeast":
    raise SystemExit(f"unexpected steps 40-42 {steps[39:42]}")

here = find(1054, 634, "northern edge")
rejoin = find(1082, 620, "Unreal Estate")
room = here
for direction in ("east", "northeast"):
    room = quow_map._exits[room][SHORT[direction]]
if room != rejoin:
    raise SystemExit("east northeast did not rejoin Unreal Estate")

note41 = steps[40][1]
note42 = steps[41][1]
steps[40] = ("east", note41)
steps[41] = ("northeast", note42)
end = replay(steps, here, 41)
end_room = quow_map._rooms[end]
if end_room["name"] != "lobby of the Palace Guard":
    raise SystemExit(f"replay ended at {end_room}")

purpose, notes = disc_db.route_meta("Morpork")
disc_db.save_route("Morpork", steps, purpose, "Morpork", notes)
again = disc_db.load_route("Morpork")
print("MORPORK", len(again), again[39], again[40], again[41], again[42])

combined = disc_db.load_route("Ankh-Morpork")
ankh = disc_db.load_route("Ankh")
if len(combined) != 1369 or len(ankh) != 633:
    raise SystemExit(f"combined {len(combined)} ankh {len(ankh)}")
if combined[:633] != ankh:
    raise SystemExit("combined prefix is not the Ankh route")
old_tail = combined[633:]
diffs = [
    (i + 1, old_tail[i][0], again[i][0])
    for i in range(736)
    if old_tail[i][0] != again[i][0]
]
print("combined diffs before", diffs)
new_combined = ankh + again
c_purpose, c_notes = disc_db.route_meta("Ankh-Morpork")
disc_db.save_route("Ankh-Morpork", new_combined, c_purpose, "Ankh-Morpork", c_notes)
saved = disc_db.load_route("Ankh-Morpork")
print("COMBINED", len(saved), saved[673], saved[674], "tail match", saved[633:] == again)
