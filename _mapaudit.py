import disc_db

disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT map_name, COUNT(*) AS n,
               SUM(CASE WHEN x IS NULL OR y IS NULL THEN 1 ELSE 0 END) AS missing
        FROM dbo.daftjunk_room
        GROUP BY map_name
        ORDER BY map_name
        """
    )
    print("DAFTJUNK_ROOM")
    for row in cur.fetchall():
        print(f"  {row[0]} {row[1]} missing_xy {row[2]}")
    cur.execute(
        """
        SELECT map_name, COUNT(*) AS n,
               SUM(CASE WHEN x IS NULL OR y IS NULL THEN 1 ELSE 0 END) AS missing
        FROM dbo.location_map
        GROUP BY map_name
        ORDER BY map_name
        """
    )
    print("LOCATION_MAP")
    for row in cur.fetchall():
        print(f"  {row[0]} {row[1]} missing_xy {row[2]}")
    cur.execute("SELECT COUNT(*) FROM dbo.room_map")
    print("ROOM_MAP", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM dbo.location")
    print("LOCATION", cur.fetchone()[0])
