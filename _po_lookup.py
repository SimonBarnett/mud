import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT l.location_id, l.name, l.notes, e.direction, e.to_name
    FROM dbo.location l
    LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
    WHERE l.name LIKE '%post%'
       OR l.notes LIKE '%post%'
       OR e.to_name LIKE '%post%'
       OR l.name LIKE '%mail%'
       OR l.name LIKE '%Widdershins%'
       OR l.name LIKE '%headquarters%'
    ORDER BY l.location_id, e.direction
    """
)
for row in cur.fetchall():
    print(tuple(row))
