"""Check how the bounce rooms parse exits. No game commands."""
from __future__ import annotations

import re
from pathlib import Path

import hunt_loop as h
import quow_map
import _mapgo

quow_map.load()
plain = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
moves = list(re.finditer(r">> '(southwest|northeast)'", plain))
# Show the last west/northeast arrival and the parsed exits.
shown = 0
for match in reversed(moves):
    chunk = plain[match.start() : match.start() + 1100]
    if "west and northeast" not in chunk and "northeast and southwest" not in chunk:
        continue
    room = chunk
    print("MOVE", match.group(1))
    print("exits_of", h.exits_of(room))
    print("printed", _mapgo.printed_exits(room))
    print("phrase", _mapgo.exit_phrase(room))
    print("---")
    shown += 1
    if shown >= 4:
        break

dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
for room_id, label in (
    ("406334106e389bb7eb78c60ff281f9d70d6b118d", "406334"),
    ("7c875531923e374d1c3f428021285cdc478b06c6", "7c8755"),
    ("9287d7c0da461831c6e2e89ae3606a5a6786c310", "9287"),
    ("64bdcecfe4896c6956049246eba1ecc6f37a4a32", "64bd"),
):
    print("ROOM", label)
    for direction in ("west", "northeast", "southwest", "northwest"):
        nxt = _mapgo.quow_neighbour(room_id, direction)
        rest = quow_map.shortest_path(nxt, dest) if nxt else None
        print(" ", direction, None if rest is None else len(rest) + 1)

# What current_fix would choose now, and what a west/northeast look chooses
# if here_id is each bounce room.
west_room = "There are two obvious exits: west and northeast."
ne_room = "There are two obvious exits: northeast and southwest."
for room_id in (
    "9287d7c0da461831c6e2e89ae3606a5a6786c310",
    "406334106e389bb7eb78c60ff281f9d70d6b118d",
    "7c875531923e374d1c3f428021285cdc478b06c6",
):
    print(
        room_id[:8],
        "westroom",
        _mapgo.hunt_choice(room_id, dest, west_room, "southwest"),
        "neroom last sw",
        _mapgo.hunt_choice(room_id, dest, ne_room, "southwest"),
        "neroom last ne",
        _mapgo.hunt_choice(room_id, dest, ne_room, "northeast"),
    )
