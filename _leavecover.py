import pathlib
import re
import collections

import hunt_loop
import spectator
import area_locations
import disc_db

text = hunt_loop.plain(pathlib.Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
direction = r"(?:northeast|northwest|southeast|southwest|north|south|east|west|up|down|in|out|backward|forward)"
missed = collections.Counter()
hit = collections.Counter()
for line in spectator.event_lines(text.splitlines()):
    s = re.sub(r"^>\s*", "", line.strip())
    if not re.search(rf"\bleaves?\s+{direction}\b", s, re.I):
        continue
    names = spectator.departure_names(s)
    if names is None:
        missed[s] += 1
    else:
        hit[s] += 1
print("recognized directional departure lines:", sum(hit.values()))
print("unrecognized directional departure lines:", sum(missed.values()))
for line, n in missed.most_common(60):
    print(f"MISS {n}: {line}")

print("\nroute_to_store:", area_locations.route_to_store()[:2])

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT location_id, name, notes
        FROM dbo.location
        WHERE name LIKE '%gods'' collar%'
           OR name LIKE '%people who are wandering%'
           OR notes LIKE '%sell loot here%'
           OR name LIKE '%general store%'
           OR name LIKE '%quaint store%'
        ORDER BY location_id
        """
    )
    for row in cur.fetchall():
        notes = " ".join((row[2] or "").split())[:90]
        print(f"LOC {row[0]} | {' '.join((row[1] or '').split())[:150]} | {notes}")
    cur.execute(
        """
        SELECT l.location_id, l.name, e.direction, e.to_name
        FROM dbo.location l
        LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE l.location_id >= 670
        ORDER BY l.location_id, e.direction
        """
    )
    print("\nrecent locations and exits")
    for row in cur.fetchall():
        print(row[0], "|", " ".join((row[1] or "").split())[:110], "|", row[2], "->", " ".join((row[3] or "").split())[:90])
