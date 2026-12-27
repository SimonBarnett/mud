import route_graph as g
start = "here on the west side of the plaza of broken moons, the action is \\ still as frantic as the rest"
# find exact
hits = [n for n in g.names() if "west side of the plaza of broken moons" in n.lower() and n.lower().startswith("here")]
print("STARTS")
for n in hits:
    print(repr(n[:120]))
goal = [n for n in g.names() if "eastern edge of sator square" in n.lower()]
print("GOALS", len(goal))
for n in goal:
    print(repr(n[:120]))
if hits and goal:
    path = g.shortest(hits[0], goal[0])
    print("PATH", None if path is None else len(path))
    if path:
        for d, dest in path:
            print(d, dest[:80].replace("\n", " "))
