import re
from pathlib import Path
import route_graph
import room_map
import hunt_loop as h

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
room = h.latest_room(text)
print("LATEST ROOM START:")
print(h.plain(room)[:500])
print("--- name_room:", repr(route_graph.name_room(h.plain(room))))
print("--- identify:", repr(route_graph.identify(h.plain(room))))

parts = re.split(r"(?m)^>> ", h.plain(text))
blocks = []
for part in parts[-40:]:
    parsed = room_map.room_from_block(part)
    if parsed:
        blocks.append((part.splitlines()[0][:60], parsed["brief"][:140], parsed["exits"], parsed["minimap"].replace("\n", "/")))
print("--- recent room blocks ---")
for item in blocks[-12:]:
    print(item)

stores = [
    "this quaint store on filigree street makes a brisk trade in all manner of items",
    "filigree general store",
    "Mrs Green's second-hand shop, Zephire Street",
    "General shop on Elm Street",
    "Holbrook's General Store, Pigsty Hill",
    "J. R. Hartley's general store, Cheap Street",
    "Ming Lane general store",
    "Manny's useful things, Vagabond Street",
]
here = route_graph.name_room(h.plain(room))
for store in stores:
    path = route_graph.shortest(here, store)
    print("path", store, None if path is None else len(path))
