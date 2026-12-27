import route_graph

pairs = [
    ("filigree street is so crowded", "it's a far cry"),
    ("peach pie", "this is turnwise broadway"),
    ("Northwestern extreme of Upper Broadway", "Palace Guard training area"),
    ("Palace Guard headquarters entrance", "Palace Guard training area"),
]
names = route_graph.names()

def one(prefix):
    hits = [name for name in names if name.lower().startswith(prefix.lower())]
    return hits[0] if len(hits) == 1 else hits

for a, b in pairs:
    start, goal = one(a), one(b)
    print("FROM", start if isinstance(start, str) else start)
    print("TO", goal if isinstance(goal, str) else goal)
    if not isinstance(start, str) or not isinstance(goal, str):
        continue
    path = route_graph.shortest(start, goal)
    if path is None:
        print("  none")
        continue
    for i, (direction, dest) in enumerate(path, 1):
        print(f"  {i} {direction} -> {dest[:70]}")
    print()
