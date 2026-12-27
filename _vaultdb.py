"""List saved vault locations from the disc database. Sends no MUD command."""
import disc_db

conn = disc_db.connect()
cur = conn.cursor()
cur.execute(
    """
    SELECT location_id, name, notes
    FROM dbo.location
    WHERE name LIKE '%vault%' OR notes LIKE '%vault%' OR name LIKE '%locker%'
       OR notes LIKE '%locker%' OR name LIKE '%strongroom%' OR notes LIKE '%cubby%'
    ORDER BY location_id
    """
)
for row in cur.fetchall():
    print(row[0], "|", row[1], "|", (row[2] or "")[:240])
conn.close()
