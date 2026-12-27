import collections
import disc_db
import route_graph as g
from _circhunt import key_of

disc_db.ensure()
names = g.names()
usable = [n for n in names if g.usable(n)]
by_key = collections.defaultdict(list)
for n in usable:
    by_key[key_of(n)].append(n)
print("usable", len(usable), "keys", len(by_key), "dup keys", sum(1 for v in by_key.values() if len(v) > 1))

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT l.name, e.direction, e.to_name
        FROM dbo.location l
        JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE e.to_name IS NOT NULL
        """
    )
    rows = cur.fetchall()

known = set(names)
exact = fuzzy = miss = 0
misses = collections.Counter()
for src, direction, dest in rows:
    if dest in known:
        exact += 1
        continue
    hits = by_key.get(key_of(dest), [])
    if len(hits) == 1:
        fuzzy += 1
        continue
    # prefix: dest contained in exactly one usable name or vice versa
    low = dest.lower().strip()
    if len(low) >= 24:
        contains = [n for n in usable if low[:40] in n.lower() or n.lower()[:40] in low]
        if len(contains) == 1:
            fuzzy += 1
            continue
    miss += 1
    misses[dest[:80].replace("\n", " ")] += 1
print("edges", len(rows), "exact", exact, "fuzzy", fuzzy, "miss", miss)
print("top misses")
for text, n in misses.most_common(25):
    print(f"  {n:3} {text}")
