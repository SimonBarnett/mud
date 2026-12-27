import sqlite3
from pathlib import Path

db = Path(r"C:\mud\daftjunk\quow\cowbar\maps\_quowmap_database.db")
con = sqlite3.connect(str(db))
cur = con.cursor()
print("tables:")
for row in cur.execute("select name from sqlite_master where type='table'"):
    print(row[0])

print("--- rooms matching pishe/pool/willow ---")
q = """
select r.room_id, r.map_id, r.xpos, r.ypos, r.room_short
from rooms r
where lower(r.room_short) like '%pishe%'
   or lower(r.room_short) like '%life pool%'
   or lower(r.room_short) like '%weeping willow%'
   or lower(r.room_short) like '%apothecary%'
   or lower(r.room_short) like '%rock pool%'
"""
for row in cur.execute(q):
    print(row)

print("--- known pool id ---")
rid = "24a9548b102fa70ee55ea2afcaa683f7d0dabb11"
print(cur.execute("select room_id, map_id, xpos, ypos, room_short from rooms where room_id=?", (rid,)).fetchone())
print("exits:")
for row in cur.execute("select exit, connect_id from room_exits where room_id=?", (rid,)):
    print(row)

print("--- bank ---")
bid = "faf3b7313a9c3dbd4a75a528230ce2545e689d7f"
print(cur.execute("select room_id, map_id, xpos, ypos, room_short from rooms where room_id=?", (bid,)).fetchone())
print("bank exits:")
for row in cur.execute("select exit, connect_id from room_exits where room_id=?", (bid,)):
    print(row)
