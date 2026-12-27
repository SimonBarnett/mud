import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT l.name, e.direction, e.to_name
    FROM dbo.location l
    LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
    WHERE l.name LIKE '%seudopolis%' OR l.name LIKE '%atch%' OR l.name LIKE '%hort Street%'
       OR l.name LIKE '%cell%' OR l.name LIKE '%Yard%'
    ORDER BY l.name, e.direction
    """
)
rows = cur.fetchall()
print("rows", len(rows))
for row in rows:
    print(f"{row[0]} | {row[1] or ''} -> {row[2] or ''}")
