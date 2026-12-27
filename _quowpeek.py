import sqlite3
import zipfile
from pathlib import Path

pkg = Path(r"C:\mud\daftjunk\quow\discworldquowmaps.mpackage")
out = Path(r"C:\mud\daftjunk\quow\mudlet")
out.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(pkg) as zf:
    names = zf.namelist()
    print("MPACKAGE files", len(names))
    for name in names:
        print(" ", name, zf.getinfo(name).file_size)
    zf.extractall(out)

for label, path in (
    ("mudlet", out / "assets" / "_quowmap_database.db"),
    ("tintin", Path(r"C:\mud\daftjunk\quow\quow-tintin.db")),
):
    print("DB", label, path, path.exists(), path.stat().st_size if path.exists() else 0)
    if not path.exists():
        # find db
        found = list(out.rglob("*.db"))
        print(" found", found)
        if label == "mudlet" and found:
            path = found[0]
        else:
            continue
    con = sqlite3.connect(path)
    cur = con.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cur.fetchall()]
    print(" tables", tables)
    if "rooms" in tables:
        cur.execute("PRAGMA table_info(rooms)")
        print(" rooms cols", cur.fetchall())
        cur.execute("SELECT COUNT(*) FROM rooms")
        print(" rooms", cur.fetchone()[0])
        cur.execute("SELECT map_id, COUNT(*) FROM rooms GROUP BY map_id ORDER BY COUNT(*) DESC")
        print(" by map")
        for row in cur.fetchall():
            print("  ", row)
    if "maps" in tables:
        cur.execute("PRAGMA table_info(maps)")
        print(" maps cols", cur.fetchall())
        cur.execute("SELECT * FROM maps")
        for row in cur.fetchall():
            print("  map", row)
    con.close()
