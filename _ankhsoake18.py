import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
for x, y in ((228, 466), (228, 480), (242, 480), (214, 452), (228, 452), (242, 452), (256, 466), (256, 452)):
    if not any(abs(r["x"] - x) <= 3 and abs(r["y"] - y) <= 3 for r in rooms):
        rooms.append({"map": "Ankh-Morpork", "x": x, "y": y, "kind": "circle", "name": None, "shop_id": None})
m._rooms["Ankh-Morpork"] = rooms
for start in ((242, 480), (256, 479), (228, 480), (214, 480), (270, 479), (256, 466)):
    print(start, "north", m.snap("Ankh-Morpork", start[0], start[1], "north"), "east", m.snap("Ankh-Morpork", start[0], start[1], "east"))

print("rooms y 440-470 x 230-280")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 230 <= r["x"] <= 280 and 430 <= r["y"] <= 480:
        print(r["x"], r["y"], r["kind"], r.get("name"))
