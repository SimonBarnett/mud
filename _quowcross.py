"""Cross-check Quow rooms, duplicate exits, and the live vault text."""
import sqlite3
from collections import Counter
from pathlib import Path

import hunt_loop
import quow_map

quow_map.load()
con = sqlite3.connect(quow_map.DB_PATH)
cur = con.cursor()

print("=== duplicate exit names ===")
dups = cur.execute(
    """
    SELECT room_id, lower(exit), COUNT(*)
    FROM room_exits
    GROUP BY room_id, lower(exit)
    HAVING COUNT(*) > 1
    """
).fetchall()
print("dup groups", len(dups))
for row in dups[:20]:
    print(row, cur.execute(
        "SELECT connect_id, exit, guessed FROM room_exits WHERE room_id=? AND lower(exit)=?",
        (row[0], row[1]),
    ).fetchall())

print("=== empty exit names ===")
print(cur.execute("SELECT COUNT(*) FROM room_exits WHERE exit IS NULL OR exit=''").fetchone()[0])

print("=== map 99 overlap ===")
print("map99", cur.execute("SELECT COUNT(*) FROM rooms WHERE map_id=99").fetchone()[0])
print("shorts on both 99 and another map", cur.execute(
    """
    SELECT COUNT(*) FROM rooms a
    JOIN rooms b ON lower(a.room_short)=lower(b.room_short) AND b.map_id<>99
    WHERE a.map_id=99
    """
).fetchone()[0])

print("=== same short+map count ===")
print(cur.execute(
    """
    SELECT COUNT(*) FROM (
      SELECT map_id, lower(room_short) s, COUNT(*) n
      FROM rooms GROUP BY map_id, lower(room_short) HAVING COUNT(*)>1
    )
    """
).fetchone()[0])

print("=== rooms with no exits ===")
print(cur.execute(
    """
    SELECT COUNT(*) FROM rooms r
    WHERE NOT EXISTS (SELECT 1 FROM room_exits e WHERE e.room_id=r.room_id)
    """
).fetchone()[0])
print("ankh no-exit", cur.execute(
    """
    SELECT COUNT(*) FROM rooms r
    WHERE map_id=1 AND NOT EXISTS (SELECT 1 FROM room_exits e WHERE e.room_id=r.room_id)
    """
).fetchone()[0])

print("=== vault neighbours ===")
for room_id, short, x, y in cur.execute(
    "SELECT room_id, room_short, xpos, ypos FROM rooms WHERE map_id=1 AND xpos=978 AND ypos=807"
):
    print(room_id, short, x, y)
    print(" out", cur.execute("SELECT exit, connect_id FROM room_exits WHERE room_id=?", (room_id,)).fetchall())
    print(" in", cur.execute("SELECT room_id, exit FROM room_exits WHERE connect_id=?", (room_id,)).fetchall())

print("=== barbican plaza rooms ===")
for row in cur.execute(
    """
    SELECT room_id, xpos, ypos, room_short FROM rooms
    WHERE map_id=1 AND lower(room_short) LIKE '%barbican%'
    """
):
    print(row)
    print(" ", cur.execute("SELECT exit, connect_id FROM room_exits WHERE room_id=?", (row[0],)).fetchall())

con.close()

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-200000:])
at = plain.lower().rfind("obvious exit")
print("=== LAST ROOM ===")
print(plain[max(0, at - 700) : at + 180])

# vault excerpt
low = plain.lower()
vat = low.rfind("iron-lined room")
print("=== LAST VAULT ===")
if vat >= 0:
    print(plain[max(0, vat - 200) : vat + 500])
else:
    print("no vault in last 200k")

print("=== db files ===")
for path in (
    Path(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db"),
    Path(r"C:\mud\daftjunk\quow\quow-tintin.db"),
):
    print(path.name, path.stat().st_size if path.exists() else "missing")
