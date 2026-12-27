import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT TOP 30 name
    FROM dbo.room_map
    WHERE name LIKE '%Phedre%' OR name LIKE '%King''s Bridge%' OR name LIKE '%boutiques%'
    """
)
print("room_map cols")
cur.execute("SELECT TOP 1 * FROM dbo.room_map")
print([d[0] for d in cur.description])
