import daftjunk_minimap as m

x, y = 732, 32
print("candidates east of 732,32")
for r in m.rooms("Ankh-Morpork"):
    dx = r["x"] - x
    dy = r["y"] - y
    if dx <= 0:
        continue
    dist = (dx * dx + dy * dy) ** 0.5
    if dist > 40:
        continue
    print(r["x"], r["y"], r["kind"], round(dist, 1), r.get("name"))
print("snap", m.snap("Ankh-Morpork", 732, 32, "east", "circle"))
print("near 746,32", [ (r["x"], r["y"], r["kind"]) for r in m.rooms("Ankh-Morpork") if abs(r["x"]-746)<=6 and abs(r["y"]-32)<=6 ])
