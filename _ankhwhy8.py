import daftjunk_minimap as m

print("snap", m.snap("Ankh-Morpork", 480, 368, "northeast"))
rooms = m.rooms("Ankh-Morpork")
step = (1, -1)
length = 2 ** 0.5
ux, uy = 1 / length, -1 / length
scored = []
for room in rooms:
    dx = room["x"] - 480
    dy = room["y"] - 368
    if dx <= 0 or dy >= 0:
        continue
    ahead = dx * ux + dy * uy
    dist = (dx*dx + dy*dy) ** 0.5
    if dist > 90 or ahead <= 0:
        continue
    align = ahead / dist
    if align < 0.62:
        continue
    scored.append((round(dist,1), round(align,2), room["x"], room["y"]))
for item in sorted(scored)[:12]:
    print(item)
