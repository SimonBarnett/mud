import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT street_name, exits, brief, notes
        FROM dbo.place
        WHERE is_store = 1
        ORDER BY street_name, exits
        """
    )
    rows = cur.fetchall()
    print("stores", len(rows))
    for street, exits, brief, notes in rows:
        print(f"{street} [{exits}] {' '.join((brief or '').split())[:100]}")
