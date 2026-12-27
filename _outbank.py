"""Leave the Lancrastian bank northeast onto Widdershins Broadway."""
import hunt_loop as h
import _waycir as w

room = w.room_now()
low = w.flat(room)
if "lancrastian farmers" not in low:
    print("NOT BANK")
    print(low[:240])
    raise SystemExit(2)
if h.exits_of(room) != ["northeast"]:
    print("BAD EXITS", h.exits_of(room))
    raise SystemExit(2)
h.send("northeast")
room = w.here()
if not w.has_room(room):
    room = w.room_now()
low = w.flat(room)
print(low[:400])
print("EXITS", h.exits_of(room))
if "widdershins broadway" not in low or "lancrastian" in low:
    raise SystemExit(2)
print("STREET")
