import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
print("around 480,368")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 450 <= r["x"] <= 520 and 330 <= r["y"] <= 400:
        print(r["x"], r["y"], r["kind"], r.get("name"))

print("walk from 410,438")
x, y = 410, 438
for direction in ("northeast", "east", "east", "northeast", "northeast", "northeast"):
    nxt = m.snap("Ankh-Morpork", x, y, direction)
    print(direction, None if not nxt else (nxt["x"], nxt["y"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]

print("ne candidates from 480,368")
for r in rooms:
    dx = r["x"] - 480
    dy = r["y"] - 368
    if dx > 0 and dy < 0 and (dx*dx+dy*dy) ** 0.5 <= 40:
        print(r["x"], r["y"], dx, dy)
