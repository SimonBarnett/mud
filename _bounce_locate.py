"""Locate after each bounce step and see which choice that id makes."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h
import quow_map
import _mapgo

quow_map.load()
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
raw = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = h.plain(raw)

# Find the hunt entry northwest whose next room is the gravel junction.
marks = list(re.finditer(r">> '(northwest|southwest|northeast|north|east)'\r?\n", plain))
entry = None
for index, match in enumerate(marks):
    if match.group(1) != "northwest":
        continue
    nxt = plain[match.end() : match.end() + 800]
    if "southwest, southeast and northwest" in nxt:
        entry = index
print("ENTRY", entry)
if entry is None:
    raise SystemExit(1)

last = "northwest"
for match in marks[entry : entry + 12]:
    # Console prefix through this arrival, before the next command.
    end = match.end()
    nxt = re.search(r"\n>> '", plain[end:])
    prefix = plain[: end + (nxt.start() if nxt else 800)]
    room = prefix
    # Latest room exits from this prefix.
    exits = h.exits_of(room)
    fix = daftjunk_minimap.locate(prefix)
    if not fix.get("room_id"):
        fix = daftjunk_minimap.locate(prefix)
    here = fix.get("room_id") or ""
    place = quow_map.place_of(here) or {}
    room_text = "There are obvious exits: " + ", ".join(exits) + "."
    choice, remain = _mapgo.hunt_choice(here, dest, room_text, last) if here else ("", 0)
    print(
        f"moved {match.group(1):10} exits={exits} "
        f"fix={here[:8]} {place.get('name')} {place.get('x')},{place.get('y')} "
        f"choice={choice} remain={remain} last={last}"
    )
    last = match.group(1)

print("\nROOMS matching observed bounce choices")
# Observed decision points:
# NE/SW last southwest -> southwest
# west/northeast last southwest -> northeast
# NE/SW last northeast -> northeast   (the continuing one)
# NE/SW last northeast -> southwest   (the turn at the other end)
need = [
    ("northeast and southwest", "southwest", "southwest"),
    ("west and northeast", "southwest", "northeast"),
    ("northeast and southwest", "northeast", "northeast"),
    ("northeast and southwest", "northeast", "southwest"),
]
for exits, last, want in need:
    hits = []
    room = "There are obvious exits: " + exits + "."
    for room_id, info in quow_map._rooms.items():
        if info.get("map_id") != 1:
            continue
        if "tump" not in (info.get("name") or "").lower() and "endless" not in (info.get("name") or "").lower():
            continue
        choice, _remain = _mapgo.hunt_choice(room_id, dest, room, last)
        if choice == want:
            hits.append((info.get("x"), info.get("y"), info.get("name"), room_id[:8], choice))
    print(exits, "last", last, "want", want, "hits", len(hits))
    for row in hits[:12]:
        print("  ", row)
