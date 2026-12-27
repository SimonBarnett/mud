from collections import deque
import quow_map

quow_map.load()

def room_at(map_id, x, y):
    for room_id, room in quow_map._rooms.items():
        if room["map_id"] == map_id and room["x"] == x and room["y"] == y:
            return room_id, room
    return "", {}

for coord in ((942, 858), (928, 872), (620, 802), (634, 802), (648, 816)):
    room_id, room = room_at(1, *coord)
    print("ROOM", coord, room.get("name"))
    for direction, dest in quow_map._exits.get(room_id, {}).items():
        other = quow_map._rooms.get(dest, {})
        print(" ", direction, other.get("map_id"), other.get("x"), other.get("y"), other.get("name"))

print("---SHOPS NEAR SOAP---")
for room_id, room in quow_map._rooms.items():
    if room["map_id"] not in (1, 3, 6):
        continue
    name = (room.get("name") or "").lower()
    if any(word in name for word in ("shop", "potion", "witch", "healing")) and 540 <= room.get("x", 0) <= 680 and 740 <= room.get("y", 0) <= 840:
        print(room["map_id"], room["x"], room["y"], room["name"])

start, _ = room_at(1, 942, 858)
# Prefer the shop room if found later; first path to outside small shop
goal, goal_room = room_at(1, 620, 802)
print("GOAL", goal_room.get("name"))
FULL = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "ne": "northeast", "nw": "northwest", "se": "southeast", "sw": "southwest",
    "u": "up", "d": "down",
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
        if "blood alley" in name:
            continue
        if "mended drum" in name and dest != goal:
            continue
        if room["map_id"] != 1 and dest != goal:
            continue
        step = steps + [FULL.get(direction, direction)]
        if dest == goal:
            path = step
            q.clear()
            break
        seen.add(dest)
        q.append((dest, step))
print("path", None if path is None else len(path))
if path:
    print(" ".join(path))
