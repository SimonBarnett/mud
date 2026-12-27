"""Which waypoint rooms sit in the headquarters component."""
import collections
from _planroute import clean, banned, DIRS
import disc_db

disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT name FROM dbo.location")
    locs = [r[0] for r in cur.fetchall()]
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
    if not banned(name):
        by[clean(name).lower()].append(name)
uniq = {k: v[0] for k, v in by.items() if len(v) == 1 and k}
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}
adj = collections.defaultdict(list)
for src, direction, dest in exits:
    if direction not in DIRS or direction not in BACK:
        continue
    sk, dk = clean(src).lower(), clean(dest).lower()
    if sk not in uniq or dk not in uniq or sk == dk:
        continue
    if banned(src) or banned(dest):
        continue
    adj[uniq[sk]].append((direction, uniq[dk]))
    adj[uniq[dk]].append((BACK[direction], uniq[sk]))

start = "Palace Guard headquarters entrance"
seen = set()
q = [start]
while q:
    here = q.pop()
    if here in seen:
        continue
    seen.add(here)
    for _d, dest in adj.get(here, []):
        q.append(dest)
print("reachable", len(seen))

want = (
    "leatherworking",
    "west side of the plaza of broken moons",
    "eastern edge of sator",
    "west end of hopper",
    "euphrasy street tjunction",
    "hubwards gate",
    "widdershins broadway",
    "sartorn and son",
    "quaint store on filigree",
    "filigree street is so crowded",
    "king's bridge",
    "goose gate",
    "upper broadway at esoteric",
)
print("--- euphrasy and hopper and gate rooms in or out ---")
for name in sorted(locs, key=lambda n: clean(n).lower()):
    low = clean(name).lower()
    if any(k in low for k in ("euphrasy", "hopper", "hubward", "zeph", "washer way", "contract", "minc", "onion", "losing", "second hand", "dolly")):
        flag = "IN" if name in seen else "OUT"
        print(flag, low[:100])

for w in want:
    hits = [clean(n)[:90] for n in seen if w in clean(n).lower()]
    print(f"{w}: {len(hits)}")
    for h in hits[:3]:
        print("  ", h)
