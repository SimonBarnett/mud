import sqlite3

db = sqlite3.connect(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
cur = db.cursor()
cur.execute("SELECT exit, COUNT(*) FROM room_exits GROUP BY exit ORDER BY COUNT(*) DESC")
for row in cur.fetchall():
    print(row)
cur.execute(
    """
    SELECT exit FROM room_exits
    WHERE room_id = 'faf3b7313a9c3dbd4a75a528230ce2545e689d7f'
    """
)
print("bank exits", cur.fetchall())
