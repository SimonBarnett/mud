import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("locate", {k: m.locate(text).get(k) for k in ("map", "x", "y")})
print(" ".join(block.lower().split())[:400])
print("exits", h.exits_of(block))
