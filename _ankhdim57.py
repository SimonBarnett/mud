import daftjunk_minimap as m
import hunt_loop as h

print("west", m.snap("Ankh-Morpork", 1026, 452, "west", "circle"))
print("sw", m.snap("Ankh-Morpork", 1012, 452, "southwest", "circle"))
print("south", m.snap("Ankh-Morpork", 998, 466, "south", "circle"))
print("next sw", m.snap("Ankh-Morpork", 998, 480, "southwest", "circle"))
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("landmark", m.landmark(m.room_block(h.console())))
print("exits", h.exits_of(m.room_block(h.console())))
