import hunt_loop as h
from _circhunt import fresh_room

h.send("down")
room = fresh_room()
if "north" in h.exits_of(room):
    h.send("north")
print("OUT", flush=True)
