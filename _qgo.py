"""Query graph paths from plaza rooms to Hobliet."""
import route_graph

starts = [
    "middle of the plaza of broken moons",
    "the north side of the plaza of broken moons where the wide expanse of the cham joins from the north is a busy place with people heading along the cham to another busy market area",
    "this is the northeastern end of the maul, where it connects with the plaza of broken moons",
    "northwest corner of the plaza of broken moons",
]
end = "this is hobliet the unnecessary's linear tools shop"
for start in starts:
    resolved = route_graph.resolve(start)
    print("START", resolved)
    print("PATH", route_graph.shortest(resolved or start, end))
print("EAST", route_graph.shortest(
    "the north side of the plaza of broken moons where the wide expanse of the cham joins from the north is a busy place with people heading along the cham to another busy market area",
    "this is the eastern edge of sator square, just south of where a / street joins it from the northeast",
))
