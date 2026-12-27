"""Fill the missing saved exits between the plaza and the vault."""
import disc_db

ids = (15, 92, 414, 94, 96, 97, 98, 102, 401, 453, 484, 485, 548, 572, 202)
with disc_db.connect() as con:
    cur = con.cursor()
    for loc_id in ids:
        cur.execute("SELECT name FROM dbo.location WHERE location_id = ?", loc_id)
        row = cur.fetchone()
        if not row:
            print("MISSING", loc_id)
            continue
        print(loc_id, row[0][:110])
        cur.execute(
            "SELECT direction, to_name FROM dbo.location_exit WHERE from_location_id = ? ORDER BY direction",
            loc_id,
        )
        for direction, dest in cur.fetchall():
            print("  ", direction, "->", (dest or "")[:100])
    cur.execute(
        "SELECT location_id, name FROM dbo.location WHERE name LIKE '%nestled%' OR name LIKE '%secluded%' OR name LIKE '%Maul%'"
    )
    for loc_id, name in cur.fetchall():
        print("NAME", loc_id, name[:110])
