import disc_db
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT l.name, e.direction, e.to_name
        FROM dbo.location l
        JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE l.name LIKE '%Goose%' OR l.name LIKE '%Endless Street at%'
           OR l.name LIKE '%Kicklebury Street south%'
           OR l.name LIKE '%Kicklebury just north%'
        ORDER BY l.name, e.direction
        """
    )
    for name, direction, dest in cur.fetchall():
        print(f"{direction:12} {name[:55]:55} -> {(dest or '')[:60]}")
