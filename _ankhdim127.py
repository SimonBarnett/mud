import disc_db

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    """
    SELECT street_name, exits, brief
    FROM dbo.room_map
    WHERE brief LIKE '%Salis Street%'
      AND (brief LIKE '%Cut%' OR brief LIKE '%Isle of Gods%' OR brief LIKE '%bridge%')
    """
)
seen = set()
for street, exits, brief in cur.fetchall():
    text = " ".join((brief or "").split())
    key = (exits, text[:100])
    if key in seen:
        continue
    seen.add(key)
    print(street, "|", exits)
    print(" ", text[:300])
    print("---")
