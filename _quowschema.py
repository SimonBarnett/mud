import sqlite3
from pathlib import Path
from PIL import Image

db = Path(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
con = sqlite3.connect(db)
cur = con.cursor()
for table in ("room_descriptions", "room_exits", "rooms"):
    cur.execute(f"PRAGMA table_info({table})")
    print(table, cur.fetchall())
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    print(" count", cur.fetchone()[0])

cur.execute("SELECT room_id, map_id, xpos, ypos, room_short, room_type FROM rooms WHERE room_short LIKE '%Hatchett%' OR room_short LIKE '%headquarters%' LIMIT 8")
print("HQ shorts")
for row in cur.fetchall():
    print(" ", row)

cur.execute("SELECT room_id, map_id, xpos, ypos, room_short FROM rooms WHERE room_short LIKE '%Filigree%' LIMIT 8")
print("Filigree")
for row in cur.fetchall():
    print(" ", row)

cur.execute("SELECT * FROM room_descriptions LIMIT 2")
print("desc sample", cur.fetchall())
cur.execute("SELECT * FROM room_exits LIMIT 5")
print("exit sample", cur.fetchall())

# map id hints from room shorts
cur.execute(
    """
    SELECT map_id, MIN(room_short), MAX(xpos), MAX(ypos), COUNT(*)
    FROM rooms
    GROUP BY map_id
    ORDER BY map_id
    """
)
print("MAP BOUNDS")
for row in cur.fetchall():
    print(" ", row)
con.close()

print("IMAGE SIZES")
pairs = [
    (r"C:\mud\daftjunk\Ankh-Morpork.png", r"C:\mud\daftjunk\quow\mudlet\assets\am.png"),
    (r"C:\mud\daftjunk\Bes_Pelargic.png", r"C:\mud\daftjunk\quow\mudlet\assets\bp.png"),
    (r"C:\mud\daftjunk\AM_Warriors.png", r"C:\mud\daftjunk\quow\mudlet\assets\am_warriors.png"),
    (r"C:\mud\daftjunk\AM_Buildings.png", r"C:\mud\daftjunk\quow\mudlet\assets\am_buildings.png"),
    (r"C:\mud\daftjunk\Genua.png", r"C:\mud\daftjunk\quow\mudlet\assets\genua.png"),
]
for left, right in pairs:
    a = Image.open(left)
    b = Image.open(right)
    print(Path(left).name, a.size, Path(right).name, b.size)
