import hunt_loop as h
from _circhunt import fresh_room, in_gen_store
from _nw import sentence

room = fresh_room()
print("LOOK", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
if "west" not in h.exits_of(room):
    h.halt("no west")
h.send("west")
print("STEP west", flush=True)
room = fresh_room()
print("LOOK", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)
if "south" not in h.exits_of(room):
    print("HALT south not an exit", flush=True)
    raise SystemExit
h.send("south")
print("STEP south", flush=True)
room = fresh_room()
print("HERE", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)
print("INSIDE" if in_gen_store(room) or "counter" in room.lower() else "NOT STORE", flush=True)
print("DONE", flush=True)
