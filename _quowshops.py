"""Compare named Daftjunk Ankh shops with Quow rooms of the same name."""
import sqlite3

import daftjunk_rooms
import quow_map

quow_map.load()
shops = [item for item in daftjunk_rooms.load_rooms("Ankh-Morpork") if item.get("name")]
con = sqlite3.connect(quow_map.DB_PATH)
cur = con.cursor()
exact = 0
near = 0
miss = 0
far = []
for shop in shops:
    name = str(shop["name"]).strip()
    rows = cur.execute(
        "SELECT xpos, ypos, room_short FROM rooms WHERE map_id=1 AND lower(room_short)=lower(?)",
        (name,),
    ).fetchall()
    if not rows:
        rows = cur.execute(
            "SELECT xpos, ypos, room_short FROM rooms WHERE map_id=1 AND lower(room_short) LIKE ?",
            ("%" + name.lower() + "%",),
        ).fetchall()
    if len(rows) != 1:
        miss += 1
        continue
    x, y, short = rows[0]
    dx = abs(int(x) - int(shop["x"]))
    dy = abs(int(y) - int(shop["y"]))
    if dx <= 2 and dy <= 2:
        exact += 1
    elif dx <= 20 and dy <= 20:
        near += 1
    else:
        far.append((name, shop["x"], shop["y"], x, y, short))
print("shops", len(shops), "exact", exact, "near", near, "unmatched", miss, "far", len(far))
for row in far[:25]:
    print("FAR", row)
con.close()
