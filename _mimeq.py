import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT l.name, e.direction, e.to_name
        FROM dbo.location l
        JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE l.name LIKE '%Gods%Collar%'
           OR l.name LIKE '%Lower Broadway%'
           OR l.name LIKE '%Burleigh%'
           OR l.location_id IN (580, 582, 583, 5)
        ORDER BY l.name, e.direction
        """
    )
    for row in cur.fetchall():
        print(row[0], "|", row[1], "->", row[2])
