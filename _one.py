import hunt_loop as h
from _circhunt import fresh_room
from _zeph import remember

room = fresh_room()
remember(room)
found = h.exits_of(room)
if "southeast" not in found:
    print(f"HALT southeast exits={found}", flush=True)
else:
    h.send("southeast")
    print("southeast", flush=True)
    room = fresh_room()
    remember(room)
    print("HERE", " ".join(h.exits_of(room)), flush=True)
