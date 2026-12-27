"""Retest follow_fits on the real gravel chain. No game commands."""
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
    if match.group(1) == "northwest" and "southwest, southeast and northwest" in plain[match.end() : match.end() + 800]:
        entry = index
        break

# After the entry northwest we are in 64bd. Then the bounce moves follow.
chain = [
    "64bdcecfe4896c6956049246eba1ecc6f37a4a32",
    "9287d7c0da461831c6e2e89ae3606a5a6786c310",
    "406334106e389bb7eb78c60ff281f9d70d6b118d",
    "7c875531923e374d1c3f428021285cdc478b06c6",
    "406334106e389bb7eb78c60ff281f9d70d6b118d",
    "9287d7c0da461831c6e2e89ae3606a5a6786c310",
    "406334106e389bb7eb78c60ff281f9d70d6b118d",
    "7c875531923e374d1c3f428021285cdc478b06c6",
]
for offset, match in enumerate(marks[entry : entry + 8]):
    end = match.end()
    nxt = re.search(r"\n>> '", plain[end:])
    prefix = plain[: end + (nxt.start() if nxt else 900)]
    block = daftjunk_minimap.room_block(prefix) or ""
    expect = chain[offset]
    print("MOVE", match.group(1), "expect", expect[:8], (quow_map.place_of(expect) or {}).get("name"))
    print("  printed", quow_map.printed_exits(block), "streets", quow_map.local_streets(block))
    print(
        "  follow",
        quow_map.follow_fits(expect, block),
        "agree",
        quow_map.exits_agree(expect, block),
        "street",
        quow_map.street_fits(expect, block),
    )
    # Show whether the previous room text leaked into the block.
    low = " ".join(block.split()).lower()
    print("  endless" , "endless street" in low, "gravel", "gravel path" in low)
    fix = daftjunk_minimap.locate(prefix)
    print("  locate", (fix.get("room_id") or "")[:8], fix.get("name"))
    if offset == 1:
        print("  BLOCK", " ".join(h.plain(block).split())[:400])
