"""From the west side, walk south and southwest until the saved Maul entrance."""
import hunt_loop as h
import route_graph

TARGET = "southwest side of the plaza of broken moons"
AVOID = ("enter", "backward")


def room():
    return h.plain(h.fresh_text(h.console()))


def go(step, back_to):
    chunk = h.send(step)
    if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
        h.halt(f"blocked {step}")
    arrived = route_graph.name_room(room())
    route_graph.save_room(back_to, {step: arrived}, "")
    back = h.BACK.get(step, "")
    if back:
        route_graph.save_room(arrived, {back: back_to}, "")
    h.status(f"{step} -> {arrived}")
    return arrived, back


here = route_graph.name_room(room())
h.status(f"start {here}")
for step in ("south", "southwest", "southeast"):
    found = h.exits_of(room())
    if step not in found:
        continue
    arrived, back = go(step, here)
    if arrived.lower().startswith(TARGET) or "northeastern side of the maul" in arrived.lower():
        h.status("joined the maul chain")
        break
    # One more step southward from the new room, then return to the west side.
    deeper = next((item for item in ("south", "southwest", "west") if item in h.exits_of(room()) and not item.startswith(AVOID)), "")
    if deeper:
        second, back2 = go(deeper, arrived)
        if second.lower().startswith(TARGET) or "northeastern side of the maul" in second.lower():
            h.status("joined the maul chain")
            break
        if back2:
            h.send(back2)
    if back:
        h.send(back)
else:
    h.status("southwest side not on these steps")
print("PALACE", route_graph.shortest(here, "Northwestern extreme of Upper Broadway"))
