import disc_db

purpose, notes = disc_db.route_meta("Ankh")
print("PURPOSE", purpose)
print("NOTES", notes)
print("--- hunts ---")
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT name FROM dbo.route ORDER BY name")
    for row in cur.fetchall():
        print(row[0])
