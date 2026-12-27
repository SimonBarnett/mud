"""Trace Quow replay across the latest walked rooms."""
import re
from pathlib import Path

import hunt_loop
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-2000000:])
parts = re.split(r"(?=>> ')", plain)
quow_map._here["room_id"] = ""
quow_map._here["block"] = ""
quow_map._here["move"] = ""
quow_map.load()
rows = []
pending = ""
for part in parts:
    match = re.match(r">> '([^']+)'", part)
    if match:
        pending = match.group(1).strip()
    if "obvious exit" not in part.lower():
        continue
    seeded = quow_map.seed(part)
    room_id = seeded
    how = "seed" if seeded else ""
    stepped = quow_map.command_exit(pending) in quow_map.FROM_COMPASS or pending in ("out", "in")
    if not room_id and quow_map._here["room_id"] and stepped:
        room_id = quow_map.follow(quow_map._here["room_id"], pending, part)
        how = "follow" if room_id else ""
    if not room_id:
        here = quow_map._rooms.get(quow_map._here["room_id"])
        room_id = quow_map.unique_short(part, here["map_id"] if here else None)
        how = "unique" if room_id else how
    if not room_id and quow_map._here["room_id"] and not stepped:
        room_id = quow_map._here["room_id"]
        how = "same"
    if not room_id:
        how = "miss"
    if room_id:
        quow_map._here["room_id"] = room_id
        quow_map._here["block"] = part
        if pending:
            quow_map._here["move"] = pending
    room = quow_map._rooms.get(room_id or "", {})
    exits = ""
    at = part.lower().rfind("obvious exit")
    if at >= 0:
        exits = " ".join(part[at : at + 70].split())
    rows.append((pending, how, room.get("map_id"), room.get("x"), room.get("y"), room.get("name"), exits))
    pending = ""

print("ROOMS", len(rows), "MISSES", sum(1 for row in rows if row[1] == "miss"))
for row in rows[-18:]:
    print(row)
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
