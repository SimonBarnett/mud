import disc_db
disc_db.ensure()
pats = (
    "%onion%", "%minc%", "%contract%", "%new bridge%", "%widdersh%",
    "%zeph%", "%mrs green%", "%green%", "%leather%", "%losing%",
    "%gate%", "%bridge%", "%general%", "%store%", "%quaint%",
    "%emporium%", "%hopper%", "%euphra%", "%esoteric%",
)
with disc_db.connect() as con:
    cur = con.cursor()
    seen = set()
    for p in pats:
        cur.execute("SELECT name FROM dbo.location WHERE name LIKE ?", p)
        for (name,) in cur.fetchall():
            if name in seen:
                continue
            seen.add(name)
            low = name.lower()
            if low.startswith("queued") or "exclaims" in low or "says" in low:
                continue
            print(p, "|", name[:180])
