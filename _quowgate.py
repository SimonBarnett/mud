import sqlite3

db = sqlite3.connect(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
cur = db.cursor()
cur.execute(
    """
    SELECT room_id, xpos, ypos, room_short FROM rooms
    WHERE map_id = 1 AND room_short IN (
        'Patrician''s Palace gate',
        'Broadway Fork',
        'northwestern extreme of Upper Broadway'
    )
    """
)
print("named")
for row in cur.fetchall():
    print(row)
    cur.execute("SELECT exit, connect_id FROM room_exits WHERE room_id = ?", (row[0],))
    for exit_name, connect_id in cur.fetchall():
        cur.execute("SELECT xpos, ypos, room_short, map_id FROM rooms WHERE room_id = ?", (connect_id,))
        dest = cur.fetchone()
        print("  ", exit_name, dest)

cur.execute(
    """
    SELECT map_id, xpos, ypos, room_short FROM rooms
    WHERE room_short LIKE '%iron-lined%'
       OR room_short LIKE '%Nella%'
       OR room_short LIKE '%vault%'
       OR room_short LIKE '%Barbican%'
    """
)
print("vault")
for row in cur.fetchall():
    print(" ", row)

cur.execute(
    """
    SELECT xpos, ypos, room_short FROM rooms
    WHERE map_id = 1 AND xpos BETWEEN 900 AND 960 AND ypos BETWEEN 850 AND 900
    ORDER BY ypos, xpos
    """
)
print("palace area")
for row in cur.fetchall():
    print(" ", row)
