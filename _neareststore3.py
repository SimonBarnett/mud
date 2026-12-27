from collections import deque

import disc_db
import route_graph

edges = route_graph.graph()

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT l.location_id, l.name, e.direction, e.to_name
        FROM dbo.location l
        LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE l.location_id IN (527, 566, 577, 580, 583, 676, 677, 678, 679)
        ORDER BY l.location_id, e.direction
        """
    )
    for row in cur.fetchall():
        print(row[0], "|", " ".join((row[1] or "").split())[:90], "|", row[2], "->", " ".join((row[3] or "").split())[:80])

    cur.execute(
        """
        SELECT TOP 20 location_id, name
        FROM dbo.location
        WHERE name LIKE '%filigree%'
        ORDER BY location_id
        """
    )
    print("\nFILIGREE LOCATIONS")
    filigree = cur.fetchall()
    for row in filigree:
        print(row[0], " ".join((row[1] or "").split())[:120])

def reach(start):
    seen = {start}
    q = deque([start])
    while q:
        here = q.popleft()
        for direction, dest in edges.get(here, []):
            if dest not in seen:
                seen.add(dest)
                q.append(dest)
    return seen

print("\nSTORE COMPONENT SIZES")
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT location_id, name FROM dbo.location WHERE notes LIKE '%Sell loot here%'")
    for lid, name in cur.fetchall():
        seen = reach(name)
        print(f"  {lid}: reachable {len(seen)} from {' '.join(name.split())[:70]}")

# Can any filigree street room reach the quaint store?
print("\nFILIGREE TO STORE 577")
goal = None
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT name FROM dbo.location WHERE location_id = 577")
    goal = cur.fetchone()[0]
for lid, name in filigree:
    path = route_graph.shortest(name, goal)
    if path is not None:
        print(f"  {lid}: {len(path)} steps")
