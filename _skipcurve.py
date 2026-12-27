import hunt_loop as h
from _circhunt import fresh_room
from _nw import sentence

for _ in range(6):
    text = h.plain(h.send("sip waterskin", timeout=15)).lower()
    print("SIP", "ok" if "you sip" in text else text[-80:], flush=True)
    if "you sip" not in text:
        break
for step in ("southwest", "northeast"):
    room = fresh_room()
    print("FROM", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    if step not in h.exits_of(room):
        print("HALT", step, flush=True)
        raise SystemExit
    h.send(step)
    print("STEP", step, flush=True)
room = fresh_room()
print("HERE", sentence(room), flush=True)
print("EXITS", " ".join(h.exits_of(room)), flush=True)
print("DONE", flush=True)
