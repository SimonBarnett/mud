import daftjunk_minimap as m
import disc_db

# proposed fix position for current room
x, y = 970, 816
steps = disc_db.load_route("Ankh")
print("from", x, y)
for i in range(650, len(steps)):
    direction = steps[i][0]
    nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(i+1, direction, "->", None if not nxt else (nxt["x"], nxt["y"], nxt["kind"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
