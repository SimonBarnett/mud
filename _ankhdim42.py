import daftjunk_minimap as m
import hunt_loop as h

print("east", m.snap("Ankh-Morpork", 732, 32, "east", "circle"))
print("next", m.snap("Ankh-Morpork", 746, 32, "east", "circle"))
print("north", m.snap("Ankh-Morpork", 746, 32, "north", "circle"))
print("south", m.snap("Ankh-Morpork", 746, 32, "south", "circle"))
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
