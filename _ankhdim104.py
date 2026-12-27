import daftjunk_minimap as m
import disc_db

steps = disc_db.load_route("Ankh")
x, y = 662, 648
print("start", x, y)
for i in range(553, 590):
    step = steps[i][0]
    nxt = m.snap("Ankh-Morpork", x, y, step, "circle")
    if not nxt:
        print(i + 1, step, "NONE from", x, y)
        break
    dx, dy = nxt["x"] - x, nxt["y"] - y
    print(i + 1, step, "->", nxt["x"], nxt["y"], "d", dx, dy)
    x, y = nxt["x"], nxt["y"]
