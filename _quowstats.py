import sqlite3
from collections import Counter

db = sqlite3.connect(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
cur = db.cursor()
cur.execute(
    """
    SELECT room_id, room_short FROM rooms
    WHERE map_id = 13 AND room_short = 'lobby of the Palace Guard'
    """
)
print("lobby", cur.fetchall())
cur.execute(
    """
    SELECT exit, guessed, connect_id FROM room_exits
    WHERE room_id = (SELECT room_id FROM rooms WHERE map_id = 13 AND room_short = 'lobby of the Palace Guard')
    """
)
print("lobby exits", cur.fetchall())
cur.execute(
    """
    SELECT room_id, xpos, ypos, room_short FROM rooms
    WHERE map_id = 1 AND room_short LIKE '%Bing%'
    """
)
print("ankh bing")
for row in cur.fetchall():
    print(" ", row)

# uniqueness of short + sorted compass exits on Ankh
compass = {"n", "ne", "e", "se", "s", "sw", "w", "nw", "u", "d"}
cur.execute("SELECT room_id, room_short FROM rooms WHERE map_id = 1")
rooms = cur.fetchall()
exits = {}
cur.execute("SELECT room_id, exit FROM room_exits")
for room_id, exit_name in cur.fetchall():
    exits.setdefault(room_id, set()).add(exit_name)
keys = Counter()
for room_id, short in rooms:
    key = (short.lower(), tuple(sorted(exits.get(room_id, set()) & compass)))
    keys[key] += 1
unique = sum(1 for n in keys.values() if n == 1)
print("ankh rooms", len(rooms), "unique short+compass", unique, "ambiguous keys", sum(1 for n in keys.values() if n > 1))
print("worst")
for key, n in keys.most_common(8):
    print(" ", n, key)
