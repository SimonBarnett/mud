import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT name, LEFT(notes, 240)
    FROM dbo.location
    WHERE name LIKE '%store%' OR notes LIKE '%general store%' OR name LIKE '%Shelox%'
       OR name LIKE '%Filigree Street%'
    """
)
for row in cur:
    print("---", row[0])
    print(row[1] or "")
