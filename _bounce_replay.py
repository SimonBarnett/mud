"""Replay the stable hunt from the swish store. No game commands."""
from __future__ import annotations

import quow_map
import _mapgo

quow_map.load()
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
shop = "f4660561831a03b7f6af0793596c1012e749ba20"
print("SHOP", quow_map.place_of(shop), quow_map._exits.get(shop))
street = (quow_map._exits.get(shop) or {}).get("n")
print("NORTH", street, quow_map.place_of(street), quow_map._exits.get(street or ""))

steps = [
    "north",
    "east",
    "northeast",
    "northwest",
    "north",
    "northwest",
    "north",
    "northwest",
    "southwest",
    "southwest",
    "southwest",
    "northeast",
    "northeast",
    "southwest",
    "southwest",
    "northeast",
    "northeast",
]
# Live printed exits observed after each hunt step, from the console.
live = {
    8: "southwest, southeast and northwest",
    9: "northeast and southwest",
    10: "northeast and southwest",
    11: "west and northeast",
    12: "northeast and southwest",
    13: "northeast and southwest",
}

here = shop
last = ""
print("START PATH", quow_map.shortest_path(here, dest))
for index, direction in enumerate(steps, start=1):
    nxt = _mapgo.quow_neighbour(here, direction)
    place = quow_map.place_of(nxt) or {}
    print(
        f"{index:2} {direction:10} from {here[:8]} {(quow_map.place_of(here) or {}).get('name')} "
        f"-> {nxt[:8] if nxt else 'NONE'} {place.get('name')} {place.get('x')},{place.get('y')} "
        f"exits {sorted((quow_map._exits.get(nxt) or {}).keys())}"
    )
    if not nxt:
        break
    here = nxt
    last = direction
    printed = live.get(index)
    if printed:
        room = "There are obvious exits: " + printed + "."
        choice, remain = _mapgo.hunt_choice(here, dest, room, last)
        path = quow_map.shortest_path(here, dest) or []
        print(f"    live {printed} path0 {path[:3]} choice {choice} remain {remain}")
        for step in ("northeast", "southwest", "west", "northwest", "southeast"):
            if step not in printed:
                continue
            nb = _mapgo.quow_neighbour(here, step)
            rest = quow_map.shortest_path(nb, dest) if nb else None
            print(f"      {step} rest {None if rest is None else len(rest)+1} nb {(quow_map.place_of(nb) or {}).get('name') if nb else None}")

print("\nSW-better path rooms")
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    name = (room.get("name") or "").lower()
    if "tump" not in name:
        continue
    ne = _mapgo.quow_neighbour(room_id, "northeast")
    sw = _mapgo.quow_neighbour(room_id, "southwest")
    if not ne or not sw:
        continue
    ne_rest = quow_map.shortest_path(ne, dest)
    sw_rest = quow_map.shortest_path(sw, dest)
    if ne_rest is None or sw_rest is None:
        continue
    if len(sw_rest) < len(ne_rest):
        print(room.get("x"), room.get("y"), room.get("name"), room_id[:8], "sw", len(sw_rest)+1, "ne", len(ne_rest)+1)
