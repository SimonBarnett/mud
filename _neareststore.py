from collections import deque

import area_locations
import disc_db
import hunt_loop
import route_graph
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
room = area_locations.room_from_text(text)
print("CURRENT BRIEF:", " ".join((room or {}).get("brief", "").split())[:220])
print("CURRENT EXITS:", (room or {}).get("exits"))
print("CURRENT NAME:", area_locations.location_name(room) if room else "")

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT location_id, name, notes FROM dbo.location")
    locs = [(row[0], row[1] or "", row[2] or "") for row in cur.fetchall()]
    cur.execute(
        """
        SELECT l.location_id, l.name, e.direction, e.to_name
        FROM dbo.location l
        JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        """
    )
    exits = cur.fetchall()

stores = []
for lid, name, notes in locs:
    blob = (name + " " + notes).lower()
    if "sell loot here" in blob:
        stores.append((lid, name, notes))

print("\nSTORES")
for lid, name, notes in stores:
    print(f"  {lid}: {' '.join(name.split())[:140]}")

# Current room matches: exact name, or name contained in the live brief.
live = area_locations.norm(area_locations.clean_brief(room["brief"])) if room else ""
starts = []
for lid, name, notes in locs:
    n = area_locations.norm(name)
    if not n:
        continue
    if n == live or n in live or live[:80] in n or n[:80] in live:
        starts.append((lid, name))

print("\nSTART MATCHES")
for lid, name in starts:
    print(f"  {lid}: {' '.join(name.split())[:160]}")

edges = route_graph.graph()
print("\ngraph rooms", len(edges))

def path_from(start_name, goal_name):
    return route_graph.shortest(start_name, goal_name)

best = None
for lid, name in starts:
    for sid, sname, snotes in stores:
        path = path_from(name, sname)
        if path is None:
            continue
        print(f"PATH {len(path)} from {lid} to {sid}")
        if best is None or len(path) < best[0]:
            best = (len(path), lid, name, sid, sname, path)

if best is None:
    print("\nNO DB PATH from matched current rooms to a sell-loot store")
    # Also report reachability size from each start.
    for lid, name in starts:
        seen = {name}
        q = deque([name])
        while q:
            here = q.popleft()
            for direction, dest in edges.get(here, []):
                if dest not in seen:
                    seen.add(dest)
                    q.append(dest)
        hit = [sname for _, sname, _ in stores if sname in seen]
        print(f"  from {lid}: reachable {len(seen)}, stores {len(hit)}")
else:
    n, lid, name, sid, sname, path = best
    print(f"\nNEAREST {sid}: {' '.join(sname.split())[:160]}")
    print(f"from location {lid}, {n} steps")
    print(" ".join(direction for direction, _ in path))
    for direction, dest in path:
        print(f"  {direction:12} {' '.join(dest.split())[:140]}")
