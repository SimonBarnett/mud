import daftjunk_minimap as m
for room in m.rooms("Ankh-Morpork"):
    if (room["x"], room["y"]) in {(1060, 185), (1068, 200), (1082, 242), (1026, 200)}:
        print(room)
print("from 1068,200 northwest candidates")
print(m.snap("Ankh-Morpork", 1068, 200, "northwest", "circle"))
