"""Leave Palace Guard HQ northeast, then southeast back to the Broadway fork."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
if not w.at_hq(room):
    print("NOT HQ")
    print(w.flat(room)[:240])
    raise SystemExit(2)
h.send("northeast")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
if "gate to the patrician" not in low:
    print("NOT GATE")
    print(low[:240])
    raise SystemExit(2)
if "southeast" not in h.exits_of(room):
    print("NO SOUTHEAST", h.exits_of(room))
    raise SystemExit(2)
h.send("southeast")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "northwestern extreme of upper broadway" not in low:
    raise SystemExit(2)
print("FORK")
