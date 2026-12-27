"""Leave the Tenth Egg clothes shop north onto the street."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "complete mess" not in low or "clothes are scattered" not in low:
    print("NOT SHOP")
    print(low[:240])
    raise SystemExit(2)
if "north" not in h.exits_of(room):
    print("NO NORTH", h.exits_of(room))
    raise SystemExit(2)
h.send("north")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "complete mess" in low or "tenth egg" not in low:
    raise SystemExit(2)
print("STREET")
