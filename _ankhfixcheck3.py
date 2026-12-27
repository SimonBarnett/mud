import hunt_loop as h
import daftjunk_minimap as m

block = m.room_block(h.console())
low = " ".join(block.lower().split())
print("phrase", "north wall look out onto filigree" in low)
print("LANDMARK", m.landmark(block))
print("LOCATE", {k: m.locate(h.console()).get(k) for k in ("map", "x", "y")})
