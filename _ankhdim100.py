import daftjunk_minimap as m
import disc_db

print("snap south", m.snap("Ankh-Morpork", 676, 634, "south", "circle"))
print("candidates")
for room in m.rooms("Ankh-Morpork"):
    dx = room["x"] - 676
    dy = room["y"] - 634
    if dy > 0 and dx * dx + dy * dy <= 90 * 90:
        dist = (dx * dx + dy * dy) ** 0.5
        align = dy / dist
        if align >= 0.62:
            print(room["x"], room["y"], room["kind"], round(dist, 1), round(align, 2))
steps = disc_db.load_route("Ankh")
for i in range(550, 565):
    print(i + 1, steps[i][0], " ".join(steps[i][1].split())[:90])
