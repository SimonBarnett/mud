import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("landmark", m.landmark(block))
print("locate", m.locate(text))
print("snap south", m.snap("Ankh-Morpork", 676, 634, "south", "circle"))
print("snap north back", m.snap("Ankh-Morpork", 662, 648, "north", "circle"))
print("watchman", h.watchman_present(block))
print("exits", h.exits_of(block))
