import daftjunk_minimap as m

x, y = 564, 382
step = (1, 0)
ux, uy = 1.0, 0.0
scored = []
for room in m.rooms("Ankh-Morpork"):
    dx = room["x"] - x
    dy = room["y"] - y
    if dx <= 0:
        continue
    dist = (dx*dx + dy*dy) ** 0.5
    if dist > 90 or dist == 0:
        continue
    align = dx / dist
    if align < 0.62:
        continue
    scored.append((round(align, 3), round(dist, 1), room["x"], room["y"], room["kind"]))
print("scored", len(scored))
for item in sorted(scored, key=lambda t: t[1])[:15]:
    print(item)
print("snap", m.snap("Ankh-Morpork", x, y, "east"))
print("has 634", [r for r in m.rooms("Ankh-Morpork") if r["x"] == 634 and r["y"] == 410])
