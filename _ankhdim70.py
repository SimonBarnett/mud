import daftjunk_minimap as m
import hunt_loop as h

block = m.room_block(h.console())
print("landmark", m.landmark(block))
print("locate", m.locate(h.console()))
for start, direction in (
    ((1082, 298), "northwest"),
    ((1068, 298), "north"),
    ((1068, 256), "north"),
    ((1054, 214), "north"),
    ((1054, 214), "northwest"),
):
    print(start, direction, m.snap("Ankh-Morpork", start[0], start[1], direction, "circle"))
