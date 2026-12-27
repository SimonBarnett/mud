import collections
import disc_db
import route_graph as g
from _planroute import clean, banned, DIRS

disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT name FROM dbo.location")
    locs = [row[0] for row in cur.fetchall()]
    cur.execute(
        """
        SELECT l.name, e.direction, e.to_name
        FROM dbo.location l
        JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE e.to_name IS NOT NULL
        """
    )
    exits = cur.fetchall()

by = collections.defaultdict(list)
for name in locs:
    if "zeph" in name.lower() or "hubward" in name.lower() or "onion" in name.lower() or "contract" in name.lower() or "minc" in name.lower() or "second hand" in name.lower() or "new bridge" in name.lower() or "widdersh" in name.lower() or "losing" in name.lower():
        print("LOC", "BAN" if banned(name) else "ok", "clean=", clean(name)[:100])
        by[clean(name).lower()].append(name)

print("--- exits from those ---")
want = {n for n in locs if any(k in n.lower() for k in ("zeph", "hubward", "onion", "contract", "minc", "second hand", "widdersh", "losing"))}
for src, direction, dest in exits:
    if src in want or (dest and dest in want):
        print(direction, "FROM", clean(src)[:60], "TO", clean(dest or "")[:60], "dir_ok", direction in DIRS)
