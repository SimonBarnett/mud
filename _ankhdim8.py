import daftjunk_minimap as m
import hunt_loop as h

fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"), fix.get("kind"), fix.get("name"))
block = m.room_block(h.console())
print("landmark", m.landmark(block))
print("prefer", m.prefer_kind(block))
print("street", " ".join(block.split())[:240])
