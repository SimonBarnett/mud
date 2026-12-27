import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT s.step_no, s.direction, s.note
        FROM dbo.route r
        JOIN dbo.route_step s ON s.route_id = r.route_id
        WHERE r.name = 'hq-street-circuit'
        ORDER BY s.step_no
        """
    )
    rows = cur.fetchall()
print("COUNT", len(rows))
blob = "\n".join((note or "").lower() for _n, _d, note in rows)
for word in ("sator", "zeph", "endless", "tenth", "kicklebury", "filigree", "plaza", "maul", "attic", "welcome", "brewer", "plead", "flood"):
    print(f"{word:12} {blob.count(word)}")
print("--- first 8 ---")
for n, d, note in rows[:8]:
    print(n, d, (note or "")[:90])
print("--- last 4 ---")
for n, d, note in rows[-4:]:
    print(n, d, (note or "")[:90])
