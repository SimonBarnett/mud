import hunt_loop as h
from _circhunt import fresh_room
from _hop import fight
from _nw import sentence

room = fresh_room()
who = h.living_ids(room)
print("HERE", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("WHO", ", ".join(who) if who else "-", flush=True)
if who and "granny" not in who[0].lower() and "mother" not in who[0].lower():
    fight(room)
print("DONE", flush=True)
