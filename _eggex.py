import disc_db

needles = ("tenth egg", "kicklebury", "attic bee", "zephire", "zeph")
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT location_id, name FROM dbo.location")
    locs = cur.fetchall()
    ids = {i: n for i, n in locs if any(w in n.lower() for w in needles)}
    print("LOCS", len(ids))
    if not ids:
        # show a few names containing egg
        for i, n in locs:
            if "egg" in n.lower() or "zeph" in n.lower() or "green" in n.lower():
                print("NAME", n[:140])
    else:
        q = ",".join("?" * len(ids))
        cur.execute(
            f"SELECT from_location_id, direction, to_name FROM dbo.location_exit WHERE from_location_id IN ({q})",
            *ids.keys(),
        )
        for fid, direction, to_name in cur.fetchall():
            print(f"{direction:12} | {ids[fid][:50]:50} -> {(to_name or '')[:70]}")
