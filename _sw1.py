import hunt_loop as h
from _circhunt import fresh_room
from _nw import sentence

room = fresh_room()
print("LOOK", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
if "southwest" not in h.exits_of(room):
    print("HALT southwest not an exit", flush=True)
    raise SystemExit(0)
chunk = h.send("southwest")
print(h.plain(chunk)[-800:], flush=True)
room = fresh_room()
print("HERE", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("DONE", flush=True)
