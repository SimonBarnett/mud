import disc_db
disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT name, purpose FROM dbo.route ORDER BY name")
    print("ROUTES")
    for name, purpose in cur.fetchall():
        print(f"  {name} | {(purpose or '')[:80]}")
    print("\nHUNTS")
    cur.execute("SELECT name FROM dbo.hunt")
    for (name,) in cur.fetchall():
        print(" ", name)
    words = ("new bridge", "onion", "widdershin", "mincing", "zephire", "contract", "general store", "quaint", "leather", "emporium", "hopper", "euphrasy", "hubward", "filigree")
    print("\nSTEP HITS")
    for w in words:
        cur.execute(
            """
            SELECT r.name, s.step_no, s.direction, s.note
            FROM dbo.route_step s
            JOIN dbo.route r ON r.route_id = s.route_id
            WHERE s.note LIKE ?
            ORDER BY r.name, s.step_no
            """,
            f"%{w}%",
        )
        rows = cur.fetchall()
        print(f"\n== {w} ({len(rows)})")
        for route, no, direction, note in rows[:12]:
            print(f"  {route} #{no} {direction} | {' '.join((note or '').split())[:110]}")
