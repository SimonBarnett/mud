import daftjunk_minimap as m
print("snap se", m.snap("Ankh-Morpork", 942, 802, "southeast", "circle"))
print("snap se any", m.snap("Ankh-Morpork", 942, 802, "southeast", ""))
# distances of southeast candidates
for r in m.rooms("Ankh-Morpork"):
    dx = r["x"] - 942
    dy = r["y"] - 802
    if dx > 0 and dy > 0 and (dx*dx+dy*dy)**0.5 <= 90:
        dist = (dx*dx+dy*dy)**0.5
        print(f"{r['x']:4} {r['y']:4} {r['kind']:6} dist {dist:.1f} {r.get('name') or ''}")
