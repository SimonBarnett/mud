"""Show what the hunt parser thinks is in the room. No commands."""
import hunt_loop as h

room = h.latest_room(h.console())
print("LATEST")
print(h.plain(room)[-1500:])
print("--- beings", h.beings(room))
kept = h.room_with_exits("")
print("--- kept beings", h.beings(kept))
print(h.plain(kept)[-800:])
