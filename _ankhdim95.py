import daftjunk_minimap as m
import disc_db

steps = disc_db.load_route("Ankh")
x, y = 662, 452
for i in range(542, min(len(steps), 570)):
    direction = steps[i][0]
    nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(i + 1, direction, "from", x, y, "->", None if not nxt else (nxt["x"], nxt["y"], nxt["kind"]))
    if not nxt:
        break
    # shop interiors are squares; street snaps prefer circles but the hunt uses locate, not this loop
    x, y = nxt["x"], nxt["y"]
print("rooms near 704,466")
for room in m.rooms("Ankh-Morpork"):
    if abs(room["x"] - 704) <= 20 and abs(room["y"] - 466) <= 20:
        print(room["x"], room["y"], room["kind"], room.get("name"))
