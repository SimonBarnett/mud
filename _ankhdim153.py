import daftjunk_minimap as m

print("near intersection")
for room in m.rooms("Ankh-Morpork"):
    if 740 <= room["x"] <= 860 and 450 <= room["y"] <= 540:
        print(room["x"], room["y"], room["kind"], room.get("name"))
print("snap south", m.snap("Ankh-Morpork", 816, 466, "south", "circle"))
print("snap west", m.snap("Ankh-Morpork", 816, 466, "west", "circle"))
print("snap east", m.snap("Ankh-Morpork", 816, 466, "east", "circle"))
print("snap north", m.snap("Ankh-Morpork", 816, 466, "north", "circle"))
