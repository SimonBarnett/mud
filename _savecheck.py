import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM dbo.place")
    print("places", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM dbo.place_exit")
    print("exits", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM dbo.place WHERE is_store = 1")
    print("stores", cur.fetchone()[0])
    cur.execute("SELECT name FROM dbo.hunt ORDER BY name")
    print("hunts", ", ".join(row[0] for row in cur.fetchall()))
