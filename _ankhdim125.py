import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT street_name, exits, brief
    FROM dbo.room_map
    WHERE brief LIKE '%small stone bridge%'
       OR brief LIKE '%west end of Phedre%'
       OR brief LIKE '%Kiln Lane heads northeast%'
       OR brief LIKE '%Salis Street Bridge%'
    """
)
seen = set()
for street, exits, brief in cur.fetchall():
    key = (street, exits, " ".join((brief or "").split())[:80])
    if key in seen:
        continue
    seen.add(key)
    print(street, "|", exits)
    print(" ", " ".join((brief or "").split())[:240])
    print("---")
