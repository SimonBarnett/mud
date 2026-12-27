import hunt_loop as h
import route_graph

h.send("backward")
body = h.plain(h.fresh_text(h.console()))
print(route_graph.name_room(body)[:160])
print(h.exits_of(body))
