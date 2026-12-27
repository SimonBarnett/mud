"""Replay the underdock walk on AM_Docks from candidate entrances."""
import daftjunk_minimap as m
import disc_db

rooms = m.rooms("AM_Docks")
by = {(r["x"], r["y"]): r for r in rooms}

def at(x, y):
    return by.get((x, y))

def color_name(r):
    if not r:
        return "-"
    c = r.get("color")
    return {
        (0, 0, 0): "U",
        (132, 181, 255): "~",
        (132, 132, 132): "G",
        (132, 132, 66): "O",
    }.get(c, "?")

STEP = {"north": (0, -14), "south": (0, 14), "east": (14, 0), "west": (-14, 0)}

# recorded walk after down, with expected land/water from exits
walk = [
    (176, "down", "U"),
    (177, "north", "U"),
    (178, "north", "U"),
    (179, "east", "U"),
    (180, "north", "U"),
    (181, "north", "U"),
    (182, "east", "U"),
    (183, "east", "U"),
    (184, "east", "U"),
    (185, "south", "U"),
    (186, "south", "U"),
    (187, "east", "U"),
    (188, "east", "U"),
    (189, "east", "U"),
    (190, "east", "U"),
    (191, "east", "U"),
    (192, "east", "U"),
    (193, "east", "U"),
    (194, "east", "U"),
    (195, "east", "U"),
    (196, "south", "U"),
    (197, "south", "U"),
    (198, "west", "U"),
    (199, "west", "U"),
    (200, "west", "U"),
    (201, "west", "U"),
    (202, "west", "U"),
    (203, "west", "U"),
    (204, "south", "U"),
    (205, "west", "U"),
    (206, "west", "U"),
    (207, "west", "U"),
    (208, "west", "U"),
    (209, "south", "U"),
    (210, "south", "U"),
    (211, "east", "U"),
    (212, "east", "U"),
    (213, "east", "U"),
]

starts = [(62, 48), (62, 62), (76, 90), (244, 104), (62, 34), (76, 76)]
for start in starts:
    x, y = start
    ok = True
    path = [("start", x, y, color_name(at(x, y)))]
    for num, direction, want in walk[1:]:
        dx, dy = STEP[direction]
        x, y = x + dx, y + dy
        got = color_name(at(x, y))
        path.append((f"{num}{direction}", x, y, got))
        if got != want:
            ok = False
            break
    print("START", start, "OK" if ok else "FAIL", "at", path[-1])
    if ok or start in ((62, 48), (62, 62)):
        for item in path:
            print(" ", item)

print("\ncurrent room should be after 186")
# also try snap from each start through 186
print("\nnearby of 62,48 and 62,62")
for x, y in ((62, 48), (62, 62), (62, 34), (76, 34), (62, 76)):
    print(x, y, color_name(at(x, y)), "N", color_name(at(x, y - 14)), "S", color_name(at(x, y + 14)), "E", color_name(at(x + 14, y)), "W", color_name(at(x - 14, y)))
