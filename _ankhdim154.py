import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("landmark", m.landmark(block))
print("locate", {k: m.locate(text).get(k) for k in ("map", "x", "y")})
print("snap south", m.snap("Ankh-Morpork", 816, 465, "south", "circle"))
print("snap south2", m.snap("Ankh-Morpork", 816, 480, "south", "circle"))
print("exits", h.exits_of(block))
