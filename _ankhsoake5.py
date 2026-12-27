import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")

def near(x, y):
    hits = [r for r in rooms if abs(r["x"] - x) <= 3 and abs(r["y"] - y) <= 3]
    return hits[0] if hits else None

for x, y in ((116, 465), (130, 465), (144, 465), (158, 451), (172, 451), (214, 480), (200, 483)):
    print("ROOM", x, y, near(x, y))
    for name, dx, dy in (("n", 0, -14), ("s", 0, 14), ("e", 14, 0), ("w", -14, 0), ("ne", 14, -14), ("sw", -14, 14)):
        hit = near(x + dx, y + dy)
        print(f"  {name}", None if not hit else (hit["x"], hit["y"], hit["kind"], hit.get("name")))
