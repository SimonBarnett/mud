import disc_db
disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT s.step_no, s.direction, s.note
        FROM dbo.route_step s
        JOIN dbo.route r ON r.route_id = s.route_id
        WHERE r.name = 'hq-waypoint-circuit'
        ORDER BY s.step_no
        """
    )
    for no, direction, note in cur.fetchall():
        if no >= 10:
            print(no, direction, (note or "")[:100])
