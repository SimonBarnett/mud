import hunt_loop as h
import _survey as s

room = h.latest_room(h.console())
found = h.exits_of(room)
body = s.body_of(room).split("obvious exit")[-1]
name = s.map_here(body, found, None)
h.status(f"held {name}")
