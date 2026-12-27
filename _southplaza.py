"""Print the plaza-south and Barbican rooms on the way to the vault."""
import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT location_id, name FROM dbo.location
        WHERE name LIKE '%wall to the south belongs%'
           OR name LIKE '%south side of the plaza%'
           OR name LIKE '%small gods joins%'
           OR name LIKE '%nestled%'
           OR name LIKE '%barbican plaza%'
           OR name LIKE '%Maul%'
        """
    )
    for loc_id, name in cur.fetchall():
        print(loc_id, name[:120])
        cur.execute(
            "SELECT direction, to_name FROM dbo.location_exit WHERE from_location_id = ? ORDER BY direction",
            loc_id,
        )
        for direction, dest in cur.fetchall():
            print("  ", direction, "->", (dest or "")[:100])
