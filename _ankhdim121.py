import disc_db

con = disc_db.connect()
cur = con.cursor()
needles = (
    "%opera glasses%",
    "%Opera House is just visible%",
    "%boutiques to the north and northeast%",
    "%King's Bridge leads south from Phedre%",
    "%centre of Phedre Road%",
    "%west end of Phedre%",
    "%Phedre Road runs east and west%",
    "%Phedre Road is a bustling%",
)
for needle in needles:
    cur.execute(
        """
        SELECT street_name, exits, brief
        FROM dbo.room_map
        WHERE brief LIKE ? OR street_name LIKE ?
        """,
        needle,
        needle,
    )
    rows = cur.fetchall()
    print("NEEDLE", needle, "n", len(rows))
    for street, exits, brief in rows[:4]:
        print(" ", street, "|", exits, "|", " ".join((brief or "").split())[:120])
