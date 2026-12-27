import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT l.name, e.direction, e.to_name, LEFT(l.notes, 180)
    FROM dbo.location l
    LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
    WHERE l.name LIKE '%Shelox%' OR l.name LIKE '%general%' OR l.name LIKE '%shop%'
       OR l.notes LIKE '%general%'
    ORDER BY l.name, e.direction
    """
)
for row in cur:
    print(f"{row[0]} | {row[1] or ''} -> {row[2] or ''}")
    if row[3]:
        print("   ", row[3].replace("\n", " ")[:180])
