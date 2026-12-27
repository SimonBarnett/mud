import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
for x, y in ((228, 466), (228, 480), (242, 480), (229, 495), (214, 452), (228, 452), (242, 452)):
    if not any(abs(r["x"] - x) <= 3 and abs(r["y"] - y) <= 3 for r in rooms):
        rooms.append({"map": "Ankh-Morpork", "x": x, "y": y, "kind": "circle", "name": None, "shop_id": None})
m._rooms["Ankh-Morpork"] = rooms
x, y = 214, 480
print("start", x, y)
for direction in ("east", "east", "north", "north", "east", "east", "east"):
    nxt = m.snap("Ankh-Morpork", x, y, direction)
    print(direction, nxt)
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
