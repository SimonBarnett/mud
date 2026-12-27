import daftjunk_minimap as m
import disc_db

steps = disc_db.load_route("Ankh")
x, y = 1068, 256
print("start", x, y)
for i in range(493, min(len(steps), 530)):
    direction = steps[i][0]
    nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(i + 1, direction, "from", x, y, "->", None if not nxt else (nxt["x"], nxt["y"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
