"""Compare the official Cow Bar database with the local Mudlet copy."""
import sqlite3
import zipfile
from pathlib import Path

zip_path = Path(r"C:\mud\daftjunk\quow\quow_cowbar.zip")
print("zip", zip_path.stat().st_size)
with zipfile.ZipFile(zip_path) as zf:
    names = zf.namelist()
    print("entries", len(names))
    for name in names:
        if name.lower().endswith((".db", ".png", ".xml")):
            info = zf.getinfo(name)
            print(f"{info.file_size:10} {name}")
    db_names = [name for name in names if name.lower().endswith(".db")]
    out = Path(r"C:\mud\daftjunk\quow\cowbar")
    out.mkdir(exist_ok=True)
    zf.extractall(out)

local = Path(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
print("local", local.stat().st_size)

def stats(path: Path) -> None:
    con = sqlite3.connect(path)
    cur = con.cursor()
    tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    print(path.name, "tables", tables)
    if "rooms" in tables:
        print(" rooms", cur.execute("SELECT COUNT(*) FROM rooms").fetchone()[0])
        print(" maps", cur.execute("SELECT COUNT(DISTINCT map_id) FROM rooms").fetchone()[0])
        print(" exits", cur.execute("SELECT COUNT(*) FROM room_exits").fetchone()[0])
        print(" missing xy", cur.execute("SELECT COUNT(*) FROM rooms WHERE xpos IS NULL OR ypos IS NULL").fetchone()[0])
    con.close()

stats(local)
for db in Path(r"C:\mud\daftjunk\quow\cowbar").rglob("*.db"):
    print("found", db, db.stat().st_size)
    stats(db)
