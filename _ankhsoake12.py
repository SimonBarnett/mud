import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
for x, y in (
    (186, 494), (200, 494), (201, 495), (228, 494), (229, 495),
    (228, 480), (242, 480),
    (200, 508), (201, 509), (214, 508), (215, 509), (228, 508), (229, 509),
    (214, 522), (215, 523),
):
    if not any(abs(r["x"] - x) <= 3 and abs(r["y"] - y) <= 3 for r in rooms):
        rooms.append({"map": "Ankh-Morpork", "x": x, "y": y, "kind": "circle", "name": None, "shop_id": None})
m._rooms["Ankh-Morpork"] = rooms

print("south from soake", m.snap("Ankh-Morpork", 214, 480, "south"))
for start in ((201, 495), (229, 495), (215, 509), (200, 494), (228, 494)):
    x, y = start
    print("START", start)
    for direction in ("east", "east", "north", "north"):
        nxt = m.snap("Ankh-Morpork", x, y, direction)
        if not nxt:
            print("  FAIL", direction, "from", x, y)
            break
        x, y = nxt["x"], nxt["y"]
        print(f"  {direction} {x},{y}")
