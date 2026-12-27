"""Replace hq-street-circuit with a walk whose every direction is a real saved exit."""
import re
from collections import defaultdict, deque
import disc_db
import route_graph as g

START = "Palace Guard headquarters entrance"
BUILDING = (
    "shop", "store", "stall", "temple", "bank", "university", " hall",
    "pub", " bar", "house", "foyer", "emporium", "armoury", "smithy",
    "training", "practice", "message room", "courtyard", "vault",
    "cell", "watch house", "jolson", "potion", "blood alley",
    "mended drum", "drum pub", "tent", "grunt",
)
STREET = (
    "street", "broadway", "parade", "maul", "plaza", "road", "lane",
    "square", "gate", "soap", "cheapside", "filigree", "cham", "sator",
    "kicklebury", "turnwise", "widdershins", "alley", "corner", "junction",
)
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}


def key_of(name: str) -> str:
    low = name.lower().replace("\n", " ")
    if "gate to the patrician" in low or "patrician's palace gate" in low:
        return "patrician's palace gate"
    if "entrance to the headquarters" in low or name == START:
        return "palace guard headquarters entrance"
    low = re.sub(r"[^a-z0-9 ]+", " ", low)
    return " ".join(low.split())[:180]


def street(name: str) -> bool:
    if key_of(name) == "palace guard headquarters entrance":
        return True
    low = name.lower()
    if any(b in low for b in BUILDING):
        return False
    return any(s in low for s in STREET)


edges = g.graph()
label = {}
for name in list(edges) + [d for outs in edges.values() for _, d in outs]:
    if not street(name):
        continue
    k = key_of(name)
    if k not in label or len(name) > len(label[k]):
        label[k] = " ".join(name.split())[:180]

fwd = {}
for src, outs in edges.items():
    if not street(src):
        continue
    a = key_of(src)
    for direction, dest in outs:
        if not street(dest):
            continue
        b = key_of(dest)
        if a != b:
            fwd.setdefault(a, {}).setdefault(b, direction)

adj = defaultdict(list)
eid = 0
seen_pair = set()
for a, outs in fwd.items():
    for b, direction in outs.items():
        back = BACK.get(direction)
        if not back or fwd.get(b, {}).get(a) != back:
            continue
        pair = tuple(sorted((a, b)))
        if pair in seen_pair:
            continue
        seen_pair.add(pair)
        adj[a].append((direction, b, eid))
        adj[b].append((back, a, eid))
        eid += 1

start = "palace guard headquarters entrance"
comp = set()
stack = [start]
while stack:
    here = stack.pop()
    if here in comp or here not in adj:
        continue
    comp.add(here)
    for _, dest, _ in adj[here]:
        stack.append(dest)
adj = {n: [e for e in adj[n] if e[1] in comp] for n in comp}
odd = [n for n in comp if len(adj[n]) % 2]


def bfs(src):
    dist = {src: 0}
    prev = {src: None}
    q = deque([src])
    while q:
        here = q.popleft()
        for direction, dest, e in adj[here]:
            if dest not in dist:
                dist[dest] = dist[here] + 1
                prev[dest] = (here, direction, e)
                q.append(dest)
    return dist, prev


idx_dist = {}
idx_prev = {}
for n in odd:
    idx_dist[n], idx_prev[n] = bfs(n)

N = len(odd)
INF = 10**9
dp = [INF] * (1 << N)
dp[0] = 0
choice = {}
for mask in range(1 << N):
    if dp[mask] >= INF:
        continue
    bit = 0
    while bit < N and mask & (1 << bit):
        bit += 1
    if bit >= N:
        continue
    for j in range(bit + 1, N):
        if mask & (1 << j):
            continue
        nmask = mask | (1 << bit) | (1 << j)
        cost = dp[mask] + idx_dist[odd[bit]][odd[j]]
        if cost < dp[nmask]:
            dp[nmask] = cost
            choice[nmask] = (bit, j)

extra = defaultdict(int)
mask = (1 << N) - 1
while mask:
    bit, j = choice[mask]
    a, b = odd[bit], odd[j]
    here = b
    while here != a:
        prev_n, direction, e = idx_prev[a][here]
        extra[e] += 1
        here = prev_n
    mask ^= (1 << bit) | (1 << j)

remain = {e: 1 + extra[e] for e in range(eid)}
tour = []


def euler(here):
    while True:
        found = None
        for direction, dest, e in adj[here]:
            if remain.get(e, 0) > 0:
                found = (direction, dest, e)
                break
        if not found:
            break
        direction, dest, e = found
        remain[e] -= 1
        euler(dest)
        tour.append((here, direction, dest))


euler(start)
tour.reverse()
breaks = sum(1 for i in range(1, len(tour)) if tour[i][0] != tour[i - 1][2])
# every direction must be the stored exit between those exact keys
bad = []
for a, direction, b in tour:
    if fwd.get(a, {}).get(b) != direction:
        bad.append((a, direction, b))
if breaks or tour[0][0] != start or tour[-1][2] != start or bad:
    raise SystemExit(f"invalid breaks={breaks} bad={len(bad)} start={tour[0][0]} end={tour[-1][2]}")

steps = [(direction, label[dest][:180]) for _, direction, dest in tour]
disc_db.save_route(
    "hq-street-circuit",
    steps,
    "Two-way streets from the Palace Guard entrance. Each step is a saved exit of the room just left.",
    "headquarters street circuit",
    "Starts and ends at the Palace Guard headquarters entrance. No buildings. Directions match saved exits.",
)
print(f"SAVED {len(steps)} rooms {len(comp)} odd {len(odd)}")
for i, (direction, note) in enumerate(steps, 1):
    print(f"{i}. {direction} -> {note[:70]}")
