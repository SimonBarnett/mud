from collections import deque
from pathlib import Path

import area_locations
import disc_db
import room_map
import route_graph

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
room = area_locations.room_from_text(text)
print("fingerprint", room.get("fingerprint"))
print("street", room.get("street_name"))
print("minimap:")
print(room.get("minimap"))

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT room_map_id, street_name, exits, brief, fingerprint
        FROM dbo.room_map
        WHERE fingerprint = ?
           OR brief LIKE '%people who are wandering around this area of Gods%'
           OR brief LIKE '%Tall brick buildings tower over this part of Gods%'
        """,
        room.get("fingerprint"),
    )
    print("\nROOM MAP MATCHES")
    for row in cur.fetchall():
        print(row[0], "|", row[1], "|", row[2], "|", " ".join((row[3] or "").split())[:120], "|", row[4])

    cur.execute("SELECT location_id, name FROM dbo.location")
    locs = [(row[0], row[1] or "") for row in cur.fetchall()]

print("\nCOLLAR LOCATIONS")
collar = []
for lid, name in locs:
    low = name.lower()
    if "collar" in low or "wandering around this area" in low or "tall brick buildings tower" in low or "coffee shop" in low:
        collar.append((lid, name))
        print(f"  {lid}: {' '.join(name.split())[:150]}")

edges = route_graph.graph()
stores = []
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT location_id, name, notes FROM dbo.location WHERE notes LIKE '%Sell loot here%' OR notes LIKE '%sell loot here%'")
    stores = [(row[0], row[1] or "") for row in cur.fetchall()]

print("\nREACH FROM COLLAR ROOMS")
best = None
for lid, name in collar:
    seen = {name}
    q = deque([(name, [])])
    found = None
    while q:
        here, path = q.popleft()
        for direction, dest in edges.get(here, []):
            if dest in seen:
                continue
            step = path + [(direction, dest)]
            if any(dest == sname for _, sname in stores):
                found = step
                q.clear()
                break
            seen.add(dest)
            q.append((dest, step))
    store_hit = ""
    if found:
        store_hit = found[-1][1]
        print(f"  {lid}: {len(found)} steps to {' '.join(store_hit.split())[:80]}")
        if best is None or len(found) < best[0]:
            best = (len(found), lid, name, found)
    else:
        print(f"  {lid}: reachable {len(seen)}, no store")

if best:
    print("\nNEAREST FROM A COLLAR ROW")
    print(best[1], " ".join(best[2].split())[:120])
    print(" ".join(d for d, _ in best[3]))
