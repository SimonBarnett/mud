"""Verify the gravel-path hunt choices after the bounce fix. No commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h
import quow_map
import _mapgo

quow_map.load()
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
plain = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
marks = list(re.finditer(r">> '(northwest|southwest|northeast)'\r?\n", plain))
entry = None
for index, match in enumerate(marks):
    if match.group(1) == "northwest" and "southwest, southeast and northwest" in plain[match.end() : match.end() + 800]:
        entry = index
        break

# First gravel arrival after leaving Endless Street.
match = marks[entry + 1]
end = match.end()
nxt = re.search(r"\n>> '", plain[end:])
prefix = plain[: end + (nxt.start() if nxt else 900)]
block = daftjunk_minimap.room_block(prefix) or ""
print("F streets", quow_map.local_streets(block))
print("F street_fits 9287", quow_map.street_fits("9287d7c0da461831c6e2e89ae3606a5a6786c310", block))
print("F follow 9287", quow_map.follow_fits("9287d7c0da461831c6e2e89ae3606a5a6786c310", block))
print("F exits_of", h.exits_of(block))
print("F printed", _mapgo.printed_exits(block))

chain = [
    ("64bdcecfe4896c6956049246eba1ecc6f37a4a32", "southwest, southeast and northwest", "northwest"),
    ("9287d7c0da461831c6e2e89ae3606a5a6786c310", "northeast and southwest", "southwest"),
    ("406334106e389bb7eb78c60ff281f9d70d6b118d", "northeast and southwest", "southwest"),
    ("7c875531923e374d1c3f428021285cdc478b06c6", "west and northeast", "southwest"),
]
print("CHOICES")
for room_id, exits, last in chain:
    room = "There are obvious exits: " + exits + "."
    choice, remain = _mapgo.hunt_choice(room_id, dest, room, last)
    place = quow_map.place_of(room_id) or {}
    print(place.get("x"), place.get("y"), room_id[:8], "last", last, "choice", choice, "remain", remain)

print("LOOP", _mapgo._hunt_looping(["a", "b", "a", "b", "a", "b"]))
print("LOOP3", _mapgo._hunt_looping(["a", "b", "c", "a", "b", "c", "a", "b", "c"]))
print("NOLOOP", _mapgo._hunt_looping(["a", "b", "c", "d", "e", "f"]))
