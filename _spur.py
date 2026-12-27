import disc_db
from collections import deque
import route_graph as g

edges = g.graph()

def keep(name: str) -> bool:
    low = name.lower()
    if any(b in low for b in (
        "shop", "store", "stall", "armoury", "bank", "emporium", "juice bar",
        "pub", "house", "temple", "vault",
    )):
        return False
    return any(w in low for w in ("street", "kicklebury", "endless", "tenth egg", "attic bee", "gate"))

adj = {}
for src, hops in edges.items():
    if not keep(src):
        continue
    for direction, dest in hops:
        if keep(dest) and dest != src:
            adj.setdefault(src, []).append((direction, dest))

start = "Attic Bee at Kicklebury Street"
seen = {start}
steps = []

def walk(node):
    for direction, dest in adj.get(node, []):
        if dest in seen:
            continue
        steps.append((direction, dest))
        seen.add(dest)
        walk(dest)
        back = {"north":"south","south":"north","east":"west","west":"east",
                "northeast":"southwest","southwest":"northeast",
                "northwest":"southeast","southeast":"northwest"}.get(direction, "?")
        steps.append((back, node))

walk(start)
print("SPUR_STEPS", len(steps), "ROOMS", len(seen))
print("ENDLESS_ROOMS", sum(1 for n in seen if "endless" in n.lower()))
print("TENTH", sum(1 for n in seen if "tenth" in n.lower()))
# how far the chain actually got
ends = [n for n in seen if "limping" in n.lower() or "scabbard" in n.lower() or "washer" in n.lower()]
for n in ends:
    print("REACH", n[:100])

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT s.step_no, s.note
        FROM dbo.route r
        JOIN dbo.route_step s ON s.route_id = r.route_id
        WHERE r.name = 'hq-street-circuit'
          AND (s.note LIKE '%ttic%' OR s.note LIKE '%icklebury%' OR s.note LIKE '%enth Egg%' OR s.note LIKE '%ndless%')
        ORDER BY s.step_no
        """
    )
    rows = cur.fetchall()
print("CIRCUIT_HITS", len(rows))
for n, note in rows[:12]:
    print(n, (note or "")[:90])
