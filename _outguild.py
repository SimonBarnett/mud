"""Leave the Merchants' Guild west onto Baker Street."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "plush interior of the guild of merchants" not in low:
    print("NOT GUILD")
    print(low[:240])
    raise SystemExit(2)
if "west" not in h.exits_of(room):
    print("NO WEST", h.exits_of(room))
    raise SystemExit(2)
h.send("west")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "plush interior" in low or "baker street" not in low:
    raise SystemExit(2)
print("STREET")
