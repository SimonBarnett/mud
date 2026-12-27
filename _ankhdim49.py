import daftjunk_minimap as m
import hunt_loop as h

print("south", m.snap("Ankh-Morpork", 1096, 438, "south", "circle"))
print("west", m.snap("Ankh-Morpork", 1096, 452, "west", "circle"))
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
