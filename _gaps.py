import disc_db
disc_db.ensure()
with disc_db.connect() as con:
    cur = con.cursor()
    for route in ("sartorn-to-onion", "lolinda-to-sartorn", "tenth-egg-to-sartorn", "all-directions"):
        print("\nROUTE", route)
        cur.execute(
            """
            SELECT s.step_no, s.direction, LEFT(s.note, 100)
            FROM dbo.route_step s JOIN dbo.route r ON r.route_id = s.route_id
            WHERE r.name = ? ORDER BY s.step_no
            """,
            route,
        )
        rows = cur.fetchall()
        if route == "all-directions":
            for no, d, note in rows:
                if no < 40 or 110 <= no <= 188:
                    print(f"  {no:3} {d:10} {' '.join((note or '').split())[:100]}")
        else:
            for no, d, note in rows:
                print(f"  {no:3} {d:10} {' '.join((note or '').split())[:100]}")
    print("\nLOC southern/brewer/rime/collar")
    cur.execute("SELECT name FROM dbo.location")
    for (name,) in cur.fetchall():
        low = name.lower()
        if any(k in low for k in ("southern end", "northern end", "brewer", "rime street", "collar", "knuckle", "new br")):
            print(" ", " ".join(name.split())[:120])
