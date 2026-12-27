import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute("SELECT name FROM dbo.location WHERE name LIKE '%ueen%' OR name LIKE '%eneral%' OR name LIKE '%Filigree%'")
print("LOCS")
for row in cur:
    print(row[0])
cur.execute("SELECT name, notes FROM dbo.hunt")
print("HUNTS")
for row in cur:
    print("---", row[0])
    print((row[1] or "")[:500])
