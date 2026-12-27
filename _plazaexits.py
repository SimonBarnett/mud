"""Print saved exits for plaza, Small Gods, and Barbican rooms."""
import disc_db

needles = (
    "plaza of broken moons",
    "street of small gods",
    "barbican",
    "sandelfon",
    "nella",
    "vault",
    "headquarters entrance",
    "palace gate",
    "upper broadway fork",
)
with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute("SELECT location_id, name FROM dbo.location")
    rows = cur.fetchall()
    for loc_id, name in rows:
        low = (name or "").lower()
        if not any(bit in low for bit in needles):
            continue
        cur.execute(
            "SELECT direction, to_name FROM dbo.location_exit WHERE from_location_id = ? ORDER BY direction",
            loc_id,
        )
        exits = cur.fetchall()
        print(loc_id, name[:90])
        for direction, dest in exits:
            print("   ", direction, "->", (dest or "")[:70])
