import daftjunk_minimap as m
import hunt_loop as h

print("has", any(r["x"] == 550 and r["y"] == 18 for r in m.rooms("Ankh-Morpork")))
print("north", m.snap("Ankh-Morpork", 550, 32, "north", "circle"))
print("east", m.snap("Ankh-Morpork", 550, 18, "east", "circle"))
print("west", m.snap("Ankh-Morpork", 550, 18, "west", "circle"))
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
