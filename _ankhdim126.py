import disc_db
import daftjunk_minimap as m

con = disc_db.connect()
cur = con.cursor()
cur.execute("SELECT name, purpose FROM dbo.route WHERE name = 'Ankh'")
print("route", cur.fetchone())
cur.execute(
    """
    SELECT h.name, h.notes
    FROM dbo.hunt h
    JOIN dbo.route r ON r.route_id = h.route_id
    WHERE r.name = 'Ankh'
    """
)
print("hunt", cur.fetchall())
cur.execute(
    """
    SELECT street_name, exits, brief
    FROM dbo.room_map
    WHERE brief LIKE '%small stone bridge towards the Isle%'
       OR brief LIKE '%crosses over the small stone bridge%'
       OR exits LIKE '%northwest and southeast%'
    """
)
seen = set()
for street, exits, brief in cur.fetchall():
    text = " ".join((brief or "").split())
    if "Salis" not in text and "Cut" not in text and "bridge" not in text.lower():
        continue
    key = (exits, text[:90])
    if key in seen:
        continue
    seen.add(key)
    print(street, "|", exits)
    print(" ", text[:260])
    print("---")

print("shore circles")
for room in m.rooms("Ankh-Morpork"):
    if room["kind"] == "circle" and 500 <= room["x"] <= 820 and 720 <= room["y"] <= 800:
        print(room["x"], room["y"])
