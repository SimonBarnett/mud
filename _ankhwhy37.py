import daftjunk_minimap as m

print("near dimwell start")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 200 <= r["x"] <= 280 and 250 <= r["y"] <= 330:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("from 242,284")
for direction in ("southeast", "east", "south"):
    print(direction, m.snap("Ankh-Morpork", 242, 284, direction, "circle"))
print("from 256,298 se", m.snap("Ankh-Morpork", 256, 298, "southeast", "circle"))
print("from 270,312 se", m.snap("Ankh-Morpork", 270, 312, "southeast", "circle"))
print("from 284,312 se", m.snap("Ankh-Morpork", 284, 312, "southeast", "circle"))
print("from 298,326 se", m.snap("Ankh-Morpork", 298, 326, "southeast", "circle"))
print("from 312,340 se", m.snap("Ankh-Morpork", 312, 340, "southeast", "circle"))
