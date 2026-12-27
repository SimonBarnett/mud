"""Trace hunt_choice against the live bounce exits. No game commands."""
from __future__ import annotations

import re
from pathlib import Path

import hunt_loop as h
import quow_map
import _mapgo

quow_map.load()
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
plain = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))

# Full room slices for the first gravel arrivals.
marks = list(re.finditer(r">> '(northwest|southwest|northeast)'\r?\n", plain))
# Use the last occurrence of the entry northwest before the bounce.
entry = None
for index, match in enumerate(marks):
    if match.group(1) != "northwest":
        continue
    nxt = plain[match.end() : match.end() + 700]
    if "southwest, southeast and northwest" in nxt or "southwest, southeast, and northwest" in nxt:
        entry = index
print("ENTRY INDEX", entry, "MARKS", len(marks))
if entry is not None:
    for match in marks[entry : entry + 8]:
        chunk = plain[match.start() : match.start() + 1400]
        # Cut at the next command echo.
        cut = re.search(r"\n>> '", chunk[5:])
        room = chunk if not cut else chunk[: cut.start() + 5]
        print("MOVE", match.group(1), "exits_of", h.exits_of(room), "printed", _mapgo.printed_exits(room))
        phrase = _mapgo.exit_phrase(room)
        print("  phrase", phrase[:160])

# Offline walk using live exit strings and Quow follow.
live_exits = [
    "southwest, southeast and northwest",  # after step 8, before step 9
    "northeast and southwest",
    "northeast and southwest",
    "west and northeast",
    "northeast and southwest",
    "northeast and southwest",
    "northeast and southwest",
    "west and northeast",
    "northeast and southwest",
    "northeast and southwest",
]
actual = [
    "southwest",
    "southwest",
    "southwest",
    "northeast",
    "northeast",
    "southwest",
    "southwest",
    "northeast",
    "northeast",
    "southwest",
]

def room_text(exits: str) -> str:
    return (
        "This is a small gravel path winding through the Tump.\n"
        f"There are obvious exits: {exits}.\n"
        "A blood bay horse arrives from the southwest.\n"
        "A blood bay horse succeeds in following you.\n"
    )

print("\nFOLLOW WALK from 64bd last=northwest")
here = "64bdcecfe4896c6956049246eba1ecc6f37a4a32"
last = "northwest"
for exits, want in zip(live_exits, actual):
    choice, remain = _mapgo.hunt_choice(here, dest, room_text(exits), last)
    nxt = _mapgo.quow_neighbour(here, choice) if choice else ""
    place = quow_map.place_of(here) or {}
    print(
        f"  {place.get('x')},{place.get('y')} {here[:8]} last={last:10} "
        f"exits={exits:32} choice={choice:10} actual={want:10} remain={remain} "
        f"-> {(nxt or '')[:8]}"
    )
    if choice != want:
        print("  MISMATCH")
    if not choice:
        break
    here = nxt or here
    last = choice

print("\nSTUCK 9287")
here = "9287d7c0da461831c6e2e89ae3606a5a6786c310"
last = "southwest"
for exits, want in zip(live_exits[1:], actual[1:]):
    choice, remain = _mapgo.hunt_choice(here, dest, room_text(exits), last)
    print(f"  last={last:10} exits={exits:32} choice={choice:10} actual={want:10}")
    last = want
