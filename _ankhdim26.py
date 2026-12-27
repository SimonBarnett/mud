import daftjunk_minimap as m

print("from 480,172")
for direction in ("north", "northeast", "southwest", "east", "northwest"):
    hit = m.snap("Ankh-Morpork", 480, 172, direction, "circle")
    print(direction, None if not hit else (hit["x"], hit["y"], hit["kind"]))
print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 440 <= r["x"] <= 560 and 80 <= r["y"] <= 210:
        print(r["x"], r["y"], r["kind"], r.get("name"))
