"""Print saved exits for Upper Broadway rooms used to leave Hatchett."""
import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        "SELECT location_id, name FROM dbo.location WHERE name LIKE '%Upper Broadway%' OR name LIKE '%Northwestern extreme%'"
    )
    for loc_id, name in cur.fetchall():
        print(loc_id, name[:110])
        cur.execute(
            "SELECT direction, to_name FROM dbo.location_exit WHERE from_location_id = ? ORDER BY direction",
            loc_id,
        )
        for direction, dest in cur.fetchall():
            print("  ", direction, "->", (dest or "")[:80])
