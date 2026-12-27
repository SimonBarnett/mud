import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT street_name, exits, brief
    FROM dbo.room_map
    WHERE brief LIKE '%west end of Phedre%'
       OR brief LIKE '%Salis Street%'
       OR (street_name LIKE '%Phedre%' AND exits LIKE '%southeast%')
    """
)
for street, exits, brief in cur.fetchall():
    print(street, "|", exits)
    print(" ", " ".join((brief or "").split())[:220])
    print("---")
