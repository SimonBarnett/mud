import disc_db

disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT TOP 30 l.location_id, l.name, m.map_name, m.x, m.y
        FROM dbo.location l
        LEFT JOIN dbo.location_map m ON m.location_id = l.location_id
        WHERE l.name LIKE '%soake%' OR l.name LIKE '%ladder%' OR l.name LIKE '%underdock%'
        ORDER BY l.location_id
        """
    )
    for row in cur.fetchall():
        print(row)
