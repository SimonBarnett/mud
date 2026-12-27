"""Walk the west side of the plaza until a step lands on the Maul chain."""
import hunt_loop as h
import route_graph

route_graph.save_room(
    "this is a large commercial property",
    {"backward": "the southeast corner of the plaza is a popular gathering place for many of the vendors in ankh-morpork"},
    "Shop. One printed exit, backward, to the southeast corner of the plaza.",
)

h.walk_to("west side of the plaza of broken moons, the action")
palace = "Northwestern extreme of Upper Broadway"
for _ in range(8):
    body = h.plain(h.fresh_text(h.console()))
    here = route_graph.identify(body) or route_graph.name_room(body)
    found = h.exits_of(body)
    if route_graph.shortest(here, palace):
        h.status(f"joined {here} in {len(route_graph.shortest(here, palace))} steps")
        break
    step = next((item for item in ("west", "southwest", "south") if item in found), "")
    if not step:
        h.halt(f"no westward exit from {here} exits={found}")
    h.status(f"try {step} from {here}")
    chunk = h.send(step)
    if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
        h.halt(f"blocked {step}")
    arrived_text = h.plain(h.fresh_text(h.console()))
    arrived = route_graph.name_room(arrived_text)
    route_graph.save_room(here, {step: arrived}, "")
    back = h.BACK.get(step, "")
    route_graph.save_room(arrived, {back: here} if back else {}, "")
    h.status(f"{step} -> {arrived}")
else:
    h.status("westward steps did not reach the palace chain")
