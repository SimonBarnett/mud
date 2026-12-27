"""East into Sartorn and Son, then stop."""
import hunt_loop as h
import route_graph
from _circhunt import fresh_room
from _only import load
from _westend import store
from _zeph import room_name

steps = load()
room = fresh_room()
found = h.exits_of(room)
print("EXITS", " ".join(found), flush=True)
if "east" not in found:
    print("HALT no east", flush=True)
    raise SystemExit(0)
prev = room_name(room)
chunk = h.send("east")
print(h.plain(chunk)[-700:], flush=True)
room = fresh_room()
name = room_name(room)
route_graph.save_room(prev, {"east": name})
steps.append(("east", prev[:160]))
store(steps)
print("HERE", name, flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("STEPS", len(steps), flush=True)
print("DONE", flush=True)
