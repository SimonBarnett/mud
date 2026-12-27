import daftjunk_minimap as m

# rooms() caches, and this process is fresh
text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("rooms has", [r for r in m.rooms("Ankh-Morpork") if r["x"] in (228, 242) and 460 <= r["y"] <= 485])
print("stamp", m.stamp(text))
print("south", m.snap("Ankh-Morpork", 228, 466, "south"))
print("east", m.snap("Ankh-Morpork", 228, 480, "east"))
print("east2", m.snap("Ankh-Morpork", 242, 480, "east"))
print("north", m.snap("Ankh-Morpork", 256, 479, "north"))
print("north2", m.snap("Ankh-Morpork", 256, 466, "north"))
