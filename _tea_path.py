import hunt_loop as h
import route_graph

h.send("look", timeout=20)
body = h.plain(h.fresh_text(h.console()))
here = route_graph.identify(body)
print("HERE", here, flush=True)
print(body[:500], flush=True)
goal = ""
for q in ("Hexual Healing", "potion shop", "Welcome Soap"):
    hit = route_graph.resolve(q)
    print("RES", q, hit, flush=True)
    if hit and not goal:
        goal = hit
if here and goal:
    steps = route_graph.shortest(here, goal)
    print("STEPS", None if steps is None else len(steps), flush=True)
    if steps:
        for direction, dest in steps:
            print(f"{direction} -> {dest}", flush=True)
print("DONE", flush=True)
