import disc_db
disc_db.ensure()
words = ("onion", "minc", "contract", "new bridge", "widdershins gate", "mrs green", "zephire street", "losing street", "scabbard")
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM dbo.location")
    print("locations", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM dbo.location_exit")
    print("exits", cur.fetchone()[0])
    for table, col in (("location", "name"), ("location", "notes"), ("location_exit", "to_name"), ("route_step", "note")):
        for w in words:
            cur.execute(f"SELECT TOP 8 {col} FROM dbo.{table} WHERE {col} LIKE ?", f"%{w}%")
            rows = [r[0] for r in cur.fetchall() if r[0]]
            print(f"\n{table}.{col} {w!r} {len(rows)}")
            for row in rows:
                print(" ", " ".join(row.split())[:160])
