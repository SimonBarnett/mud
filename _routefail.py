import re
from pathlib import Path
import area_locations as loc
import room_map
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
parts = re.split(r"(?m)^>> ", text)
prev = None
rows = []
for part in parts:
    lines = part.splitlines()
    cmd = lines[0].strip().strip("'\"") if lines else ""
    parsed = room_map.room_from_block(part)
    direction = loc.command_direction(part)
    if parsed:
        here = loc.room_key(parsed)
        rows.append((cmd[:30], direction, here[0][:85], here[1]))
        prev = here

print("last parsed room transitions:")
for row in rows[-35:]:
    print(row)

edges, names, current = loc.walked_graph()
print("\nrooms", len(names), "edge nodes", len(edges))

# Components ignoring direction
from collections import defaultdict, deque
und = defaultdict(set)
for src, outs in edges.items():
    for d, dest in outs.items():
        und[src].add(dest)
        und[dest].add(src)
seen = {current}
q = deque([current])
while q:
    n = q.popleft()
    for m in und[n]:
        if m not in seen:
            seen.add(m)
            q.append(m)
print("undirected reachable", len(seen))
stores = [k for k in names if loc.is_store(k)]
print("stores reachable undirected", [s[0][:60] for s in stores if s in seen])
print("all stores", [s[0][:70] for s in stores])

# Commands that moved without being recognized
cmds = {}
for part in parts[-400:]:
    lines = part.splitlines()
    cmd = lines[0].strip().strip("'\"") if lines else ""
    if "obvious exit" in part.lower():
        cmds[cmd] = cmds.get(cmd, 0) + 1
print("recent commands followed by room", cmds)
