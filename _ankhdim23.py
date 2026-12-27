import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("city", m.city_for(block))
print("prefer", repr(m.prefer_kind(block)))
print("shop", m.shop_match("Ankh-Morpork", block))
print("indoor", repr(m.indoor_map_for(block)))
print("landmark", m.landmark(block))
m._fix.update({"map": "", "x": None, "y": None, "room": ""})
m.replay(text)
print("replay", m._fix["map"], m._fix["x"], m._fix["y"])
print("block==room", block == m._fix.get("room"))
print("direction", m.last_direction(text))
print("snap prefer", m.snap(m._fix["map"], int(m._fix["x"]), int(m._fix["y"]), m.last_direction(text), m.prefer_kind(block)))
# show whether room_block changes across calls
print("block2 same", m.room_block(text) == block)
print("outdoors", h.outdoors(block))
