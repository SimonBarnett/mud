import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT r.name, COUNT(s.step_no)
        FROM dbo.route r
        LEFT JOIN dbo.route_step s ON s.route_id = r.route_id
        GROUP BY r.name
        ORDER BY COUNT(s.step_no) DESC
        """
    )
    for name, n in cur.fetchall():
        print(f"{n:4} {name}")
