"""Leave the Endless Street wall house with out."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "cosy livingroom" not in low:
    print("NOT HOUSE")
    print(low[:240])
    raise SystemExit(2)
h.send("out")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "cosy livingroom" in low or "endless street" not in low:
    raise SystemExit(2)
print("STREET")
