import sqlite3
import quow_map

db = r"C:\mud\daftjunk\quow\cowbar\maps\_quowmap_database.db"
con = sqlite3.connect(db)
cur = con.cursor()
for table in [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")]:
    info = list(cur.execute(f"PRAGMA table_info({table})"))
    print(table, [c[1] for c in info])

quow_map.load()
for rid in (
    "aaf8c1a3d999d0c69259fa9fa6b9828854932495",
    "ea99f3ee43cab7cd205f4c434db47c6001776fd9",
    "4c74df6f615791a23b9d9bd0d0492005543e857b",
    "fe2136425a4420fcd73696417af6224a61b01d9b",
    "c1792e3ab51538156533ee60dae6693998543be0",
):
    print("ROOM", rid, quow_map._rooms[rid]["name"], quow_map._rooms[rid]["x"], quow_map._rooms[rid]["y"])
    print("  EXITS", quow_map._exits.get(rid))
