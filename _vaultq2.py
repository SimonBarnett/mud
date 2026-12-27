"""Query Yard location exits and Filigree-to-plaza circuit steps."""
import disc_db

conn = disc_db.connect()
cur = conn.cursor()
cur.execute(
    """
    SELECT l.location_id, l.name, e.direction, e.to_name
    FROM dbo.location l
    LEFT JOIN dbo.location_exit e ON e.from_location_id = l.location_id
    WHERE l.location_id IN (293, 308, 319, 341, 342, 343, 344, 345, 346, 347, 352, 533, 534, 582, 583)
       OR l.name LIKE '%butts%'
       OR l.name LIKE '%gods%collar%'
       OR l.name LIKE '%filigree%'
       OR l.name LIKE '%plaza of broken%'
       OR l.name LIKE '%small gods%'
       OR l.name LIKE '%barbican%'
       OR l.name LIKE '%nella%'
       OR l.name LIKE '%iron-lined%'
       OR l.name LIKE '%vault%'
    ORDER BY l.location_id, e.direction
    """
)
print("--- yard/plaza exits ---")
for row in cur.fetchall():
    print(row[0], "|", (row[1] or "")[:70], "|", row[2], "|", (row[3] or "")[:70])

print("--- circuit 1-20 and 160-191 ---")
circ = disc_db.load_route("hq-street-circuit")
for i, (direction, note) in enumerate(circ, 1):
    if i <= 20 or 160 <= i <= 191:
        print(f"  {i:3} {direction:12} {note[:140]}")

print("--- other routes ---")
cur.execute("SELECT name FROM dbo.route ORDER BY name")
for row in cur.fetchall():
    print(row[0])
