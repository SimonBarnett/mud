import daftjunk_minimap as m

print("squares near junction")
for room in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 680 <= room["x"] <= 760 and 430 <= room["y"] <= 500 and room["kind"] != "circle":
        print(room["x"], room["y"], room["kind"], room.get("name"))
print("northeast from 704,466 any", m.snap("Ankh-Morpork", 704, 466, "northeast", ""))
print("northeast square", m.snap("Ankh-Morpork", 704, 466, "northeast", "square"))
