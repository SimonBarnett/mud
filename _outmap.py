"""Leave Stop Losing Your Way south onto Losing Street."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "stop losing your way" not in low:
    print("NOT SHOP")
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
if "stop losing your way" in low or "losing street" not in low:
    raise SystemExit(2)
print("STREET")
