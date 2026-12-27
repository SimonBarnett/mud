import daftjunk_minimap as m
import hunt_loop as h

block = m.room_block(h.console())
print("landmark", m.landmark(block))
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("prefer", m.prefer_kind(block))
low = " ".join(block.lower().split())
print("well", "deep in the well-to-do section" in low)
print("exits", h.exits_of(block))
