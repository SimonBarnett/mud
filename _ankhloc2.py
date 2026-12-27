import daftjunk_minimap as m
import hunt_loop as h

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
block = m.room_block(text)
print("BLOCK TAIL")
print(block[-800:])
print("UNDER", m.underdock_room(block))
print("INDOOR", m.indoor_map_for(block))
print("LAND", m.landmark(block))
print("STAMP", m.stamp(text))
print("LOW HAS", "ladder leads down to the area below the docks" in " ".join(block.lower().split()))
