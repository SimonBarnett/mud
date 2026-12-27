import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT h.name, r.name, r.purpose, COUNT(s.step_no)
        FROM dbo.hunt h
        JOIN dbo.route r ON r.route_id = h.route_id
        LEFT JOIN dbo.route_step s ON s.route_id = r.route_id
        WHERE h.name LIKE '%Morpork%' OR r.name LIKE '%Morpork%'
        GROUP BY h.name, r.name, r.purpose
        """
    )
    print("HUNTS")
    for row in cur.fetchall():
        print(row)

    cur.execute(
        """
        SELECT s.step_no, s.direction, s.note
        FROM dbo.route r
        JOIN dbo.route_step s ON s.route_id = r.route_id
        WHERE r.name = 'Morpork'
        ORDER BY s.step_no
        """
    )
    steps = cur.fetchall()
    print("steps", len(steps))
    keys = (
        "store", "shop", "elm", "holbrook", "hartley", "filigree", "quaint",
        "green", "sell", "general", "pigsty", "cheap", "mincing",
    )
    print("\nSTORE-LIKE STEPS")
    for step_no, direction, note in steps:
        blob = f"{direction} {note or ''}".lower()
        if any(k in blob for k in keys):
            print(f"{step_no:4} {direction:12} {' '.join((note or '').split())[:140]}")

    print("\nSTEPS 385-400, 445-456, 528-538, 710-720")
    want = set(range(385, 401)) | set(range(445, 457)) | set(range(528, 539)) | set(range(710, 721))
    for step_no, direction, note in steps:
        if step_no in want:
            print(f"{step_no:4} {direction:12} {' '.join((note or '').split())[:140]}")
