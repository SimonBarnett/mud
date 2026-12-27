from collections import deque
import quow_map

quow_map.load()

def room_at(x, y):
    for room_id, room in quow_map._rooms.items():
        if room["map_id"] == 1 and room["x"] == x and room["y"] == y:
            return room_id
    return ""

start = room_at(942, 858)
goal = room_at(620, 802)
FULL = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "ne": "northeast", "nw": "northwest", "se": "southeast", "sw": "southwest",
}
q = deque([(start, [])])
seen = {start}
path = None
while q:
    here, steps = q.popleft()
    for direction, dest in quow_map._exits.get(here, {}).items():
        if dest in seen or dest not in quow_map._rooms:
            continue
        room = quow_map._rooms[dest]
        name = (room.get("name") or "").lower()
        if "blood alley" in name or room["map_id"] != 1:
            continue
        step = steps + [(FULL.get(direction, direction), dest)]
        if dest == goal:
            path = step
            q.clear()
            break
        seen.add(dest)
        q.append((dest, step))

print("LEN", len(path))
here = start
print("START", quow_map._rooms[here]["name"])
for direction, dest in path:
    room = quow_map._rooms[dest]
    print(direction, room["x"], room["y"], room["name"])
