from pathlib import Path
import re

import daftjunk_minimap as m
import hunt_loop
import quow_map

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
# Fresh placement, as a restarted spectator would do.
quow_map._here["room_id"] = ""
quow_map._here["block"] = ""
quow_map._here["move"] = ""
m._fix["x"] = None
fix = m.locate(text)
print("FIX", {k: fix.get(k) for k in ("map", "x", "y", "name", "image")})
png = m.crop_png(text)
Path(r"C:\mud\daftjunk\quow\live-minimap.png").write_bytes(png)
print("CROP", len(png))

plain = hunt_loop.plain(text[-120000:])
parts = re.split(r"(?=>> ')", plain)
quow_map._here["room_id"] = ""
quow_map._here["block"] = ""
quow_map._here["move"] = ""
pending = ""
miss = 0
ok = 0
for part in parts:
    match = re.match(r">> '([^']+)'", part)
    if match:
        pending = match.group(1).strip().lower()
    if "obvious exit" not in part.lower():
        continue
    room_id = quow_map.seed(part) or quow_map.unique_short(part)
    how = "name"
    if not room_id and quow_map._here["room_id"] and pending and pending != quow_map._here["move"]:
        room_id = quow_map.follow(quow_map._here["room_id"], pending, part)
        how = "follow " + pending
    if not room_id and quow_map._here["room_id"] and quow_map.exits_fit(quow_map._here["room_id"], part, strict=False):
        room_id = quow_map._here["room_id"]
        how = "same"
    if room_id:
        quow_map._here["room_id"] = room_id
        quow_map._here["block"] = part
        if pending:
            quow_map._here["move"] = pending
        place = quow_map.place_of(room_id)
        print(f"OK {how}: {place['map']} {place['x']},{place['y']} {place['name']}")
        ok += 1
    else:
        brief = " ".join(part.split())[:120]
        print(f"MISS {pending} {brief}")
        miss += 1
    pending = ""
print("OK", ok, "MISS", miss)
