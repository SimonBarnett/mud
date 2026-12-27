import daftjunk_minimap as m

print("ankh south shore")
for room in m.rooms("Ankh-Morpork"):
    if room["kind"] == "circle" and 560 <= room["x"] <= 760 and 680 <= room["y"] <= 780:
        print(room["x"], room["y"])
