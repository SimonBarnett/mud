import hunt_loop as h
from _circhunt import fresh_room
from _nw import sentence

chunk = h.send("south")
if any(bad in chunk.lower() for bad in ("you can't go", "you cannot go", "what?")):
    h.halt("blocked south")
room = fresh_room()
print("HERE", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)
print("DONE", flush=True)
