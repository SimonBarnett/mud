import hunt_loop as h
from _circhunt import fresh_room
from _hop import fight
from _nw import sentence

SKIP = ("mother", "granny", "brerand", "troll", "old woman", "old lady")

room = fresh_room()
who = h.living_ids(room)
print("LOOK", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("WHO", ", ".join(who) if who else "-", flush=True)
if who and not any(word in who[0].lower() for word in SKIP):
    fight(room)
    room = fresh_room()
if "northeast" not in h.exits_of(room):
    print("HALT northeast not an exit", flush=True)
    raise SystemExit(0)
chunk = h.send("northeast")
print(h.plain(chunk)[-800:], flush=True)
room = fresh_room()
print("HERE", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("DONE", flush=True)
