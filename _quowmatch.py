import sqlite3
from pathlib import Path

import hunt_loop
import daftjunk_minimap as m

db = sqlite3.connect(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
cur = db.cursor()
for phrase in (
    "Palace Guard",
    "headquarters of the Ankh",
    "Robert Hatchett",
    "Bing",
    "quaint",
    "Patrician",
):
    cur.execute(
        "SELECT map_id, xpos, ypos, room_short, room_type FROM rooms WHERE room_short LIKE ? LIMIT 6",
        ("%" + phrase + "%",),
    )
    print("SHORT", phrase)
    for row in cur.fetchall():
        print(" ", row)

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
block = m.room_block(text)
print("---LIVE BLOCK---")
print(block[-1500:])
print("EXITS", hunt_loop.exits_of(block))
