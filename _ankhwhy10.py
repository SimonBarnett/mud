import daftjunk_minimap as m

print("snap", m.snap("Ankh-Morpork", 480, 368, "northeast"))
x, y = 480, 368
for direction in ("northeast", "northeast", "northeast", "south", "south"):
    nxt = m.snap("Ankh-Morpork", x, y, direction)
    print(direction, None if not nxt else (nxt["x"], nxt["y"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("stamp", m.stamp(text))
