import disc_db
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT s.step_no, s.direction, LEFT(s.note, 100)
        FROM dbo.route r
        JOIN dbo.route_step s ON s.route_id = r.route_id
        WHERE r.name = 'hq-street-circuit' AND s.step_no BETWEEN 45 AND 52
        ORDER BY s.step_no
        """
    )
    for row in cur.fetchall():
        print(row)
