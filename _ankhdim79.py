import daftjunk_minimap as m
import hunt_loop as h

block = m.room_block(h.console())
print(" ".join(block.split())[:300])
print("locate", {k: m.locate(h.console()).get(k) for k in ("map", "x", "y")})
for xy in ((984, 214), (928, 256), (914, 242), (732, 200), (690, 214), (732, 158), (676, 214), (654, 193), (664, 183), (648, 214)):
    hits = [r for r in m.rooms("Ankh-Morpork") if r["x"] == xy[0] and r["y"] == xy[1]]
    print(xy, hits[:2])
