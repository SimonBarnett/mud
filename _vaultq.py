"""Query disc locations whose names mention Bes Pelargic streets."""
import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT TOP 40 location_id, name
    FROM dbo.location
    WHERE name LIKE '%Pearl%'
       OR name LIKE '%Bridge%'
       OR name LIKE '%Serpentine%'
       OR name LIKE '%Tuna%'
       OR name LIKE '%Dragonback%'
       OR name LIKE '%Rhinu%'
       OR name LIKE '%pagoda%'
    ORDER BY location_id
    """
)
rows = cur.fetchall()
print("count", len(rows))
for row in rows:
    print(row[0], row[1])
con.close()
