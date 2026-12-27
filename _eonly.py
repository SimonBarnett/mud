import hunt_loop as h
from _circhunt import fresh_room
from _nw import sentence

room = fresh_room()
print("EXITS", " ".join(h.exits_of(room)), flush=True)
if "east" not in h.exits_of(room):
    print("HALT east not an exit", flush=True)
    raise SystemExit(0)
chunk = h.send("east")
print(h.plain(chunk)[-800:], flush=True)
room = fresh_room()
print("HERE", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("DONE", flush=True)
