import disc_db

ids = (527, 566, 577, 655, 656, 657, 658, 659, 660, 661, 678)
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT l.location_id, l.name, l.notes, e.direction, e.to_name
        FROM dbo.location l
        LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
        WHERE l.location_id IN (527, 566, 577, 655, 656, 657, 658, 659, 660, 661)
        ORDER BY l.location_id, e.direction
        """
    )
    for row in cur.fetchall():
        print(
            row[0],
            "|",
            " ".join((row[1] or "").split())[:80],
            "|",
            " ".join((row[2] or "").split())[:70],
            "|",
            row[3],
            "->",
            " ".join((row[4] or "").split())[:70],
        )
