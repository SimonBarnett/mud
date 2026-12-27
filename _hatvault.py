"""Follow saved exits from Hatchett along the plaza route."""
import disc_db

def show(cur, loc_id):
    cur.execute("SELECT name FROM dbo.location WHERE location_id = ?", loc_id)
    row = cur.fetchone()
    print(loc_id, (row[0] if row else "?")[:100])
    cur.execute(
        "SELECT direction, to_name FROM dbo.location_exit WHERE from_location_id = ? ORDER BY direction",
        loc_id,
    )
    found = {}
    for direction, dest in cur.fetchall():
        print("  ", direction, "->", (dest or "")[:90])
        found[direction] = dest
    return found

with disc_db.connect() as con:
    cur = con.cursor()
    # Resolve a destination name back to an id when unique.
    loc = 192
    route = [
        "northeast", "southeast", "northeast",
        "northeast", "northeast", "north", "northwest", "north",
        "northeast", "northeast", "north", "east",
        "north", "east", "south", "south",
    ]
    for step in route:
        exits = show(cur, loc)
        dest = exits.get(step)
        print("STEP", step, "=>", dest)
        if not dest:
            break
        cur.execute("SELECT location_id FROM dbo.location WHERE name = ?", dest)
        rows = cur.fetchall()
        if len(rows) != 1:
            print("AMBIGUOUS", len(rows))
            break
        loc = rows[0][0]
    print("END", loc)
