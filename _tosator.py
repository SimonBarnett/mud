import hunt_loop as h
import route_graph

def body():
    return h.plain(h.fresh_text(h.console()))

here = route_graph.name_room(body())
found = h.exits_of(body())
print("AT", here)
print("EXITS", found)
if "north" in found:
    h.send("north")
    arrived = route_graph.name_room(body())
    route_graph.save_room(here, {"north": arrived}, "")
    route_graph.save_room(arrived, {"south": here}, "")
    print("NORTH", arrived)
    here = arrived
path = route_graph.shortest("southwest side of the Plaza of Broken Moons", "sator square")
print("FROM PLAZA", None if path is None else len(path))
if path:
    for direction, dest in path:
        print(f"  {direction} -> {dest}")
path2 = route_graph.shortest(here, "sator square")
print("FROM HERE", here[:60], None if path2 is None else len(path2))
