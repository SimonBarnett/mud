import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("""
        SELECT l.location_id, l.name, l.updated_at, e.direction, e.to_name
        FROM dbo.location l
        LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE l.updated_at >= '2026-12-22'
        ORDER BY l.location_id, e.direction
    """)
    for row in cur.fetchall():
        print(row[0], "|", row[1][:100], "|", row[2], "|", row[3], "->", (row[4] or "")[:80])
