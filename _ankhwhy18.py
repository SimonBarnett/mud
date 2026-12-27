import daftjunk_minimap as m

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
block = m.room_block(text)
print(" ".join(block.split())[:450])
print("kind", m.prefer_kind(block))
print("dir", m.last_direction(text))
print("stamp", m.stamp(text))
print("snap", m.snap("Ankh-Morpork", 634, 410, "northeast", m.prefer_kind(block)))
print("snap plain", m.snap("Ankh-Morpork", 634, 410, "northeast"))
x, y = 634, 410
for r in m.rooms("Ankh-Morpork"):
    dx = r["x"] - x
    dy = r["y"] - y
    dist = (dx*dx + dy*dy) ** 0.5
    if dx > 0 and dy < 0 and dist <= 50:
        print(r["x"], r["y"], round(dist,1), r["kind"], r.get("name"))
