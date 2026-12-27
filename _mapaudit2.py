"""Audit Quow, Daftjunk images, and disc SQL map coverage. No MUD commands."""
from __future__ import annotations

import sqlite3
from collections import Counter
from pathlib import Path

import disc_db
import quow_map
from PIL import Image

ROOT = Path(r"C:\mud")
QUOW = ROOT / "daftjunk" / "quow" / "mudlet" / "assets"
DAFT = ROOT / "daftjunk"

quow_map.load()
print("QUOW_MEM", quow_map.counts())

con = sqlite3.connect(quow_map.DB_PATH)
cur = con.cursor()
print("QUOW_TABLES", [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")])
print("ROOMS", cur.execute("SELECT COUNT(*) FROM rooms").fetchone()[0])
print("EXITS", cur.execute("SELECT COUNT(*) FROM room_exits").fetchone()[0])
print("MAP_IDS", cur.execute("SELECT COUNT(DISTINCT map_id) FROM rooms").fetchone()[0])
print("MISSING_XY", cur.execute("SELECT COUNT(*) FROM rooms WHERE xpos IS NULL OR ypos IS NULL").fetchone()[0])
print("EMPTY_SHORT", cur.execute("SELECT COUNT(*) FROM rooms WHERE room_short IS NULL OR room_short = ''").fetchone()[0])

print("=== QUOW MAP COVERAGE ===")
rows = cur.execute(
    "SELECT map_id, COUNT(*) FROM rooms GROUP BY map_id ORDER BY map_id"
).fetchall()
missing_image = []
size_mismatch = []
unknown_maps = []
for map_id, count in rows:
    info = quow_map.MAPS.get(int(map_id))
    if not info:
        unknown_maps.append((map_id, count))
        print(f"UNKNOWN map {map_id} rooms {count}")
        continue
    name, image = info
    path = QUOW / image
    if not path.exists():
        missing_image.append((map_id, name, image, count))
        print(f"NOIMAGE {map_id} {name} {image} rooms {count}")
        continue
    im = Image.open(path)
    print(f"MAP {map_id:3} {name:28} {image:24} {im.size[0]:4}x{im.size[1]:<4} rooms {count}")
    # rooms outside image
    bad = cur.execute(
        "SELECT COUNT(*) FROM rooms WHERE map_id=? AND (xpos < 0 OR ypos < 0 OR xpos >= ? OR ypos >= ?)",
        (map_id, im.size[0], im.size[1]),
    ).fetchone()[0]
    if bad:
        print(f"  OUTSIDE {bad}")

mapped_ids = {int(r[0]) for r in rows}
for map_id, info in sorted(quow_map.MAPS.items()):
    if map_id not in mapped_ids:
        path = QUOW / info[1]
        print(f"NOROOMS {map_id} {info[0]} {info[1]} image={path.exists()}")

print("MISSING_IMAGE", missing_image)
print("UNKNOWN_MAPS", unknown_maps)

# exits pointing at missing rooms
orphan = cur.execute(
    """
    SELECT COUNT(*) FROM room_exits e
    WHERE e.room_id NOT IN (SELECT room_id FROM rooms)
       OR e.connect_id NOT IN (SELECT room_id FROM rooms)
    """
).fetchone()[0]
print("ORPHAN_EXITS", orphan)

# unique shorts
shorts = cur.execute("SELECT room_short, COUNT(*) FROM rooms GROUP BY lower(room_short)").fetchall()
unique = sum(1 for s, n in shorts if n == 1 and s and len(s) >= 12)
print("UNIQUE_SHORT_GE12", unique, "of", len(shorts))

con.close()

print("=== LOCAL DAFTJUNK PNGS ===")
pngs = sorted(p.name for p in DAFT.glob("*.png"))
print("DAFT_PNG", len(pngs))
for name in pngs:
    im = Image.open(DAFT / name)
    print(f"  {name:32} {im.size[0]}x{im.size[1]}")

print("=== SQL ===")
db = disc_db.connect()
cur = db.cursor()
for table in ("daftjunk_room", "location_map", "quow_map", "quow_room", "quow_exit", "room_map", "location"):
    try:
        n = cur.execute(f"SELECT COUNT(*) FROM dbo.{table}").fetchone()[0]
        print(f"SQL {table} {n}")
    except Exception as exc:
        print(f"SQL {table} MISSING {exc}")

try:
    cur.execute("SELECT map_name, COUNT(*), SUM(CASE WHEN x IS NULL OR y IS NULL THEN 1 ELSE 0 END) FROM dbo.daftjunk_room GROUP BY map_name ORDER BY map_name")
    for row in cur.fetchall():
        print("DAFTJUNK_ROOM", row)
except Exception as exc:
    print("DAFTJUNK_ROOM err", exc)

try:
    cur.execute("SELECT map_id, map_name, image_name, COUNT(*) FROM dbo.quow_map m LEFT JOIN dbo.quow_room r ON r.map_id = m.map_id GROUP BY m.map_id, m.map_name, m.image_name ORDER BY m.map_id")
    for row in cur.fetchall():
        print("QUOW_SQL", row)
except Exception as exc:
    print("QUOW_SQL err", exc)
    try:
        cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='quow_map'")
        print("quow_map cols", [r[0] for r in cur.fetchall()])
        cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='quow_room'")
        print("quow_room cols", [r[0] for r in cur.fetchall()])
        cur.execute("SELECT map_id, COUNT(*) FROM dbo.quow_room GROUP BY map_id ORDER BY map_id")
        for row in cur.fetchall():
            print("QUOW_ROOM", row)
    except Exception as exc2:
        print("QUOW schema err", exc2)

try:
    cur.execute("SELECT map_name, COUNT(*), SUM(CASE WHEN x IS NULL THEN 1 ELSE 0 END) FROM dbo.location_map GROUP BY map_name")
    for row in cur.fetchall():
        print("LOCATION_MAP", row)
except Exception as exc:
    print("LOCATION_MAP err", exc)

db.close()
