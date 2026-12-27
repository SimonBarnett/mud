import sqlite3

db = sqlite3.connect(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
cur = db.cursor()
cur.execute(
    """
    SELECT room_id, xpos, ypos, room_short FROM rooms
    WHERE map_id = 1 AND xpos BETWEEN 960 AND 1000 AND ypos BETWEEN 790 AND 840
    ORDER BY ypos, xpos
    """
)
for room_id, x, y, short in cur.fetchall():
    print(x, y, short)
    cur.execute("SELECT exit, connect_id FROM room_exits WHERE room_id = ?", (room_id,))
    for exit_name, connect_id in cur.fetchall():
        cur.execute("SELECT xpos, ypos, room_short FROM rooms WHERE room_id = ?", (connect_id,))
        print("  ", exit_name, cur.fetchone())
