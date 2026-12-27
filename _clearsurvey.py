"""Drop links written when every plaza room shared one name."""
import route_graph

with route_graph._connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        UPDATE e
        SET to_name = NULL
        FROM dbo.location_exit e
        JOIN dbo.location l ON l.location_id = e.from_location_id
        WHERE l.name LIKE 'either this neighbourhood%'
           OR l.name LIKE 'several groups of people%'
           OR l.name LIKE 'quite a few people%'
           OR l.name LIKE 'one or two people%'
           OR l.name LIKE 'it is a %'
           OR l.name LIKE 'with few people about%'
           OR e.to_name LIKE 'either this neighbourhood%'
           OR e.to_name LIKE 'several groups of people%'
           OR l.name = 'plaza of broken moons'
           OR l.notes LIKE 'Plaza survey%'
        """
    )
    print("cleared", cur.rowcount)
    cur.execute(
        """
        DELETE e
        FROM dbo.location_exit e
        JOIN dbo.location l ON l.location_id = e.from_location_id
        WHERE l.name LIKE '%&%' OR l.name LIKE '%|%' OR l.name LIKE '%@%'
        """
    )
    print("deleted exits", cur.rowcount)
    con.commit()

start = goal = ""
for name in route_graph.names():
    low = name.lower()
    if low.startswith("northwestern extreme of upper broadway"):
        start = name
    if low.startswith("southwest side of the plaza"):
        goal = name
print("start", start)
print("goal", goal)
print("steps", None if not start or not goal else len(route_graph.shortest(start, goal) or []))
import hunt_loop as h
body = h.plain(h.fresh_text(open("play-console.txt", encoding="utf-8", errors="replace").read()))
print("HERE", route_graph.name_room(body))
