"""Leave Sartorn and Son west onto Endless Street."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "newest scabbard shop" not in low:
    print("NOT SHOP")
    print(low[:240])
    raise SystemExit(2)
if "west" not in h.exits_of(room) and "west" not in low:
    print("NO WEST", h.exits_of(room))
    raise SystemExit(2)
h.send("west")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "newest scabbard shop" in low or "scabbard shop" not in low:
    raise SystemExit(2)
print("STREET")
