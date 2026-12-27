"""See why hunt placement lagged on the gravel path. No game commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h
import quow_map
import _mapgo

quow_map.load()
plain = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
marks = list(re.finditer(r">> '(northwest|southwest|northeast)'\r?\n", plain))
entry = None
for index, match in enumerate(marks):
    if match.group(1) != "northwest":
        continue
    if "southwest, southeast and northwest" in plain[match.end() : match.end() + 800]:
        entry = index
        break
print("ENTRY", entry)

here = "64bdcecfe4896c6956049246eba1ecc6f37a4a32"
# Walk the first 8 bounce moves and test follow_fits of the true neighbour
# against the room block at that prefix.
true = here
for match in marks[entry : entry + 8]:
    end = match.end()
    nxt = re.search(r"\n>> '", plain[end:])
    prefix = plain[: end + (nxt.start() if nxt else 900)]
    block = daftjunk_minimap.room_block(prefix)
    direction = match.group(1)
    neighbour = _mapgo.quow_neighbour(true, direction)
    print("MOVE", direction, "from", true[:8], "neigh", (neighbour or "")[:8])
    print("  block exits", quow_map.printed_exits(block) if block else None, "blocklen", len(block or ""))
    if neighbour and block:
        print(
            "  follow",
            quow_map.follow_fits(neighbour, block),
            "agree",
            quow_map.exits_agree(neighbour, block),
            "street",
            quow_map.street_fits(neighbour, block),
            "name",
            (quow_map.place_of(neighbour) or {}).get("name"),
        )
        print(
            "  true follow",
            quow_map.follow_fits(true, block),
            "true name",
            (quow_map.place_of(true) or {}).get("name"),
        )
    fix = daftjunk_minimap.locate(prefix)
    print("  locate", (fix.get("room_id") or "")[:8], fix.get("name"))
    if neighbour:
        true = neighbour

print("\nCURRENT BLOCK")
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = daftjunk_minimap.room_block(text)
print("blocklen", len(block or ""))
print(h.plain(block)[-400:] if block else "empty")
for room_id in (
    "64bdcecfe4896c6956049246eba1ecc6f37a4a32",
    "9287d7c0da461831c6e2e89ae3606a5a6786c310",
    "406334106e389bb7eb78c60ff281f9d70d6b118d",
    "7c875531923e374d1c3f428021285cdc478b06c6",
):
    print(
        room_id[:8],
        "follow",
        quow_map.follow_fits(room_id, block) if block else None,
        "agree",
        quow_map.exits_agree(room_id, block) if block else None,
        (quow_map.place_of(room_id) or {}).get("name"),
    )
