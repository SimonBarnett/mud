"""Morpork route steps from Peasant Parade toward the Barbican."""
import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    for name, lo, hi in (("Morpork", 715, 750), ("palace-ne-to-plaza", 1, 20), ("filigree-store-to-hatchett", 1, 25), ("to-vault", 1, 20)):
        print("\nROUTE", name)
        cur.execute("""
            SELECT s.step_no, s.direction, s.note
            FROM dbo.route r JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ? AND s.step_no BETWEEN ? AND ?
            ORDER BY s.step_no
        """, name, lo, hi)
        for row in cur.fetchall():
            print(row[0], row[1], " ".join(str(row[2] or "").split())[:190])
