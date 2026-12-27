import hunt_loop as h
import daftjunk_minimap as m
import disc_db

block = m.room_block(h.console())
low = " ".join(block.lower().split())
print("phrase", "where the maul leads northeast" in low, "plaza of broken moons" in low)
print("LAND", m.landmark(block))
fix = m.locate(h.console())
print("LOCATE", fix.get("map"), fix.get("x"), fix.get("y"))
x, y = int(fix["x"]), int(fix["y"])
steps = disc_db.load_route("Ankh")
for i in range(650, len(steps)):
    direction = steps[i][0]
    nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(i+1, direction, "->", None if not nxt else (nxt["x"], nxt["y"], nxt["kind"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
