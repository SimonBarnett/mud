import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
for x, y in (
    (228, 466), (214, 452), (228, 452), (242, 452),
    (228, 480), (242, 480),
    (201, 495), (229, 495),
    (201, 509), (215, 509), (229, 509), (215, 523),
):
    if not any(abs(r["x"] - x) <= 3 and abs(r["y"] - y) <= 3 for r in rooms):
        rooms.append({"map": "Ankh-Morpork", "x": x, "y": y, "kind": "circle", "name": None, "shop_id": None})
        print("add", x, y)
m._rooms["Ankh-Morpork"] = rooms
print("soake south", m.snap("Ankh-Morpork", 228, 466, "south"))
print("soake ne", m.snap("Ankh-Morpork", 228, 466, "northeast"))
print("soake north", m.snap("Ankh-Morpork", 228, 466, "north"))
print("soake west", m.snap("Ankh-Morpork", 228, 466, "west"))
for start in ((214, 480), (228, 480), (229, 495), (201, 509), (215, 509)):
    print("from", start, "east", m.snap("Ankh-Morpork", start[0], start[1], "east"), "north", m.snap("Ankh-Morpork", start[0], start[1], "north"))
