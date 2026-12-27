from collections import deque
import quow_map

quow_map.load()

def find(pred):
    for room_id, room in quow_map._rooms.items():
        if pred(room):
            return room_id
    return ""

start = find(lambda r: r["map_id"] == 1 and r["x"] == 676 and r["y"] == 721)
targets = {
    "brerand": find(lambda r: r["map_id"] == 1 and r["x"] == 336 and r["y"] == 1044),
    "shiggs": find(lambda r: r["map_id"] == 13 and r["x"] == 27 and r["y"] == 109),
}
FULL = {
    "n": "north", "s": "south", "e": "east", "w": "west",
    "ne": "northeast", "nw": "northwest", "se": "southeast", "sw": "southwest",
    "u": "up", "d": "down",
}

def path_to(goal):
    q = deque([(start, [])])
    seen = {start}
    while q:
        here, path = q.popleft()
        for direction, dest in quow_map._exits.get(here, {}).items():
            if dest in seen or dest not in quow_map._rooms:
                continue
            room = quow_map._rooms[dest]
            if room["map_id"] not in (1, 13) and dest != goal:
                continue
            if room["map_id"] in (8, 12):
                continue
            step = path + [FULL.get(direction, direction)]
            if dest == goal:
                return step
            seen.add(dest)
            q.append((dest, step))
    return None

for name, goal in targets.items():
    path = path_to(goal)
    print(name, None if path is None else len(path))
    if path:
        print(" ".join(path))
