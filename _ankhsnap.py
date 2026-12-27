import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
x, y = 256, 479
print("north candidates from", x, y)
for room in rooms:
    dx = room["x"] - x
    dy = room["y"] - y
    if dy >= 0:
        continue
    dist = (dx * dx + dy * dy) ** 0.5
    if dist <= 40:
        print(f"  {room['x']},{room['y']} dx={dx} dy={dy} dist={dist:.1f}")
print("snap", m.snap("Ankh-Morpork", 256, 479, "north"))
text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("stamp", m.stamp(text))
print("land", m.landmark(m.room_block(text)))
