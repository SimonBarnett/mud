import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT l.name, e.direction, e.to_name
    FROM dbo.location l
    JOIN dbo.location_exit e ON e.from_location_id = l.location_id
    WHERE l.notes LIKE '%boutiques to the north and%'
       OR l.notes LIKE '%Opera House is just visible%'
       OR l.name LIKE '%King''s Bridge%'
       OR l.notes LIKE '%King''s Bridge leads south%'
    ORDER BY l.name, e.direction
    """
)
for row in cur.fetchall():
    print(row[0], row[1], "->", row[2])

print("--- room_map sample ---")
cur.execute("SELECT TOP 1 * FROM dbo.room_map")
print([d[0] for d in cur.description])
