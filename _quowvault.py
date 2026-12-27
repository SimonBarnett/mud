"""Inspect Quow vault rooms, dropped exits, and descriptions."""
import sqlite3

import quow_map

quow_map.load()
con = sqlite3.connect(quow_map.DB_PATH)
cur = con.cursor()

print("=== vault-like rooms ===")
for row in cur.execute(
    """
    SELECT room_id, map_id, xpos, ypos, room_short, room_type
    FROM rooms
    WHERE lower(room_short) LIKE '%vault%'
       OR lower(room_short) LIKE '%nella%'
       OR lower(room_short) LIKE '%iron-lined%'
       OR lower(room_short) LIKE '%barbican%'
    ORDER BY map_id, room_short
    """
):
    print(row)
    exits = cur.execute(
        "SELECT exit, connect_id, guessed FROM room_exits WHERE room_id=?",
        (row[0],),
    ).fetchall()
    print("  exits", exits)

print("=== dropped memory exits ===")
rooms = {r[0] for r in cur.execute("SELECT room_id FROM rooms")}
dropped = []
for room_id, connect_id, exit_name, guessed in cur.execute(
    "SELECT room_id, connect_id, exit, guessed FROM room_exits"
):
    if room_id not in rooms or connect_id not in rooms or not exit_name:
        dropped.append((room_id, connect_id, exit_name, guessed))
print("dropped", len(dropped))
for item in dropped:
    print(item)

print("=== descriptions ===")
print("desc count", cur.execute("SELECT COUNT(*) FROM room_descriptions").fetchone()[0])
print("desc cols", [d[0] for d in cur.execute("PRAGMA table_info(room_descriptions)")])
sample = cur.execute("SELECT * FROM room_descriptions LIMIT 3").fetchall()
print("sample", sample)

print("=== room cols ===")
print([d[0] for d in cur.execute("PRAGMA table_info(rooms)")])
print("exit cols", [d[0] for d in cur.execute("PRAGMA table_info(room_exits)")])

print("=== palace / bank / filigree ===")
for phrase in (
    "lobby of the palace guard",
    "patrician's palace gate",
    "bing's first bank",
    "filigree street general store",
    "inside the vault",
):
    rows = cur.execute(
        "SELECT room_id, map_id, xpos, ypos, room_short FROM rooms WHERE lower(room_short)=?",
        (phrase,),
    ).fetchall()
    print(phrase, rows)
    for row in rows:
        print("  ", cur.execute("SELECT exit, connect_id FROM room_exits WHERE room_id=?", (row[0],)).fetchall())

print("=== maps with no rooms ===")
print(cur.execute("SELECT DISTINCT map_id FROM rooms ORDER BY map_id").fetchall())
con.close()
print("mem exits", quow_map.counts())
