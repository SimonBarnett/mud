import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT TOP 40 l.name, l.notes
    FROM dbo.location l
    WHERE l.name LIKE '%Phedre%' OR l.notes LIKE '%Phedre Road%'
    ORDER BY l.location_id
    """
)
rows = cur.fetchall()
print("count", len(rows))
for name, notes in rows:
    note = " ".join((notes or "").split())[:140]
    print(name, "|", note)
