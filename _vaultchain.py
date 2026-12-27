"""Walk saved exits from the plaza middle toward the Barbican vault."""
import disc_db

def room(cur, name_like):
    cur.execute("SELECT location_id, name FROM dbo.location WHERE name = ?", name_like)
    return cur.fetchone()

def exits(cur, loc_id):
    cur.execute(
        "SELECT direction, to_name FROM dbo.location_exit WHERE from_location_id = ? ORDER BY direction",
        loc_id,
    )
    return cur.fetchall()

with disc_db.connect() as con:
    cur = con.cursor()
    for loc_id in (401, 453, 15, 92, 414, 94, 96, 97, 102, 101, 100, 201, 400, 403):
        cur.execute("SELECT name FROM dbo.location WHERE location_id = ?", loc_id)
        name = cur.fetchone()[0]
        print(loc_id, name[:100])
        for direction, dest in exits(cur, loc_id):
            print("  ", direction, "->", (dest or "")[:90])
