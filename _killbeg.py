import hunt_loop as h
from _circhunt import fresh_room
from _hop import fight

room = fresh_room()
who = h.living_ids(room)
print("WHO", ", ".join(who) if who else "-", flush=True)
if not who or "beggar" not in who[0].lower():
    print("HALT no beggar", flush=True)
    raise SystemExit(0)
fight(room)
print("DONE", flush=True)
