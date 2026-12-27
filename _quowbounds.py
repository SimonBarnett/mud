"""Confirm every official Quow room sits on its map image."""
import sqlite3

from PIL import Image

import quow_map

quow_map.load()
print(quow_map.counts(), quow_map.DB_PATH)
con = sqlite3.connect(quow_map.DB_PATH)
cur = con.cursor()
missing = []
outside = []
for map_id, (name, image) in sorted(quow_map.MAPS.items()):
    path = quow_map.IMAGE_DIR / image
    count = cur.execute("SELECT COUNT(*) FROM rooms WHERE map_id=?", (map_id,)).fetchone()[0]
    if not path.exists():
        missing.append(image)
        print("NOIMAGE", map_id, name, image, count)
        continue
    im = Image.open(path)
    bad = cur.execute(
        "SELECT COUNT(*) FROM rooms WHERE map_id=? AND (xpos<0 OR ypos<0 OR xpos>=? OR ypos>=?)",
        (map_id, im.size[0], im.size[1]),
    ).fetchone()[0]
    if bad:
        outside.append((map_id, name, bad))
    print(f"{map_id:3} {name:28} {im.size[0]}x{im.size[1]} rooms {count} outside {bad}")
print("missing", missing)
print("outside", outside)
print("vault", cur.execute(
    "SELECT room_short, xpos, ypos FROM rooms WHERE map_id=1 AND xpos=978 AND ypos=807"
).fetchall())
con.close()
