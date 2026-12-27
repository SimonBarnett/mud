"""Leave the God Street house south onto the street."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "main living area of the small" not in low:
    print("NOT HOUSE")
    print(low[:240])
    raise SystemExit(2)
if "south" not in h.exits_of(room):
    print("NO SOUTH", h.exits_of(room))
    raise SystemExit(2)
h.send("south")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "main living area" in low:
    raise SystemExit(2)
print("STREET")
