"""Leave the Tenth Egg armoury southwest onto the street."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "retail part of the armoury" not in low:
    print("NOT ARMOURY")
    print(low[:240])
    raise SystemExit(2)
if "southwest" not in h.exits_of(room):
    print("NO SOUTHWEST", h.exits_of(room))
    raise SystemExit(2)
h.send("southwest")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "retail part of the armoury" in low or "tenth egg" not in low:
    raise SystemExit(2)
print("STREET")
