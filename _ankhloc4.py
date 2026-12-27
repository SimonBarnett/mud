import daftjunk_minimap as m

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("stamp", m.stamp(text))
print("north bend", m.snap("Ankh-Morpork", 256, 466, "north"))
x, y = 242, 452
for direction in ("east", "east", "east", "east"):
    nxt = m.snap("Ankh-Morpork", x, y, direction)
    print(direction, None if not nxt else (nxt["x"], nxt["y"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
