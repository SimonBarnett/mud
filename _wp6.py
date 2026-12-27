import disc_db
disc_db.ensure()
needles = (
    "new bridge", "widdershins gate", "hartley", "mrs green", "mrs. green",
    "onion gate", "leather", "magical supplies", "general store",
    "second-hand", "second hand", "dolly sisters",
)
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT r.name, COUNT(*)
        FROM dbo.route r
        JOIN dbo.route_step s ON s.route_id = r.route_id
        GROUP BY r.name
        ORDER BY r.name
        """
    )
    print("COUNTS")
    for name, n in cur.fetchall():
        print(f"  {n:4} {name}")
    print("\nNEEDLES")
    for w in needles:
        cur.execute(
            """
            SELECT r.name, s.step_no, s.direction, LEFT(s.note, 140)
            FROM dbo.route_step s
            JOIN dbo.route r ON r.route_id = s.route_id
            WHERE s.note LIKE ?
            ORDER BY r.name, s.step_no
            """,
            f"%{w}%",
        )
        rows = cur.fetchall()
        print(f"\n== {w} ({len(rows)})")
        for route, no, direction, note in rows[:8]:
            print(f"  {route} #{no} {direction} | {' '.join((note or '').split())[:120]}")
