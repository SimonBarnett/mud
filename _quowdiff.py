"""Diff official Cow Bar v4.96 against the Mudlet Quow copy."""
import sqlite3
from pathlib import Path

from PIL import Image

old = Path(r"C:\mud\daftjunk\quow\mudlet\assets\_quowmap_database.db")
new = Path(r"C:\mud\daftjunk\quow\cowbar\maps\_quowmap_database.db")
a = sqlite3.connect(old)
b = sqlite3.connect(new)

def rooms(con):
    return {
        row[0]: row
        for row in con.execute("SELECT room_id, map_id, xpos, ypos, room_short, room_type FROM rooms")
    }

ra, rb = rooms(a), rooms(b)
print("added", len(set(rb) - set(ra)))
print("removed", len(set(ra) - set(rb)))
changed = [rid for rid in set(ra) & set(rb) if ra[rid] != rb[rid]]
print("changed", len(changed))
for rid in list(set(rb) - set(ra))[:20]:
    print("ADD", rb[rid])
for rid in changed[:20]:
    print("CHG", ra[rid], "->", rb[rid])

ea = set(a.execute("SELECT room_id, connect_id, exit FROM room_exits"))
eb = set(b.execute("SELECT room_id, connect_id, exit FROM room_exits"))
print("exits added", len(eb - ea), "removed", len(ea - eb))
for row in list(eb - ea)[:20]:
    print("EXIT+", row, rb.get(row[0], ("?",))[4] if row[0] in rb else "?")

print("desc old", a.execute("SELECT COUNT(*) FROM room_descriptions").fetchone()[0])
print("desc new", b.execute("SELECT COUNT(*) FROM room_descriptions").fetchone()[0])
print("items old", a.execute("SELECT COUNT(*) FROM items").fetchone()[0], "new", b.execute("SELECT COUNT(*) FROM items").fetchone()[0])

print("=== image size diffs ===")
old_dir = Path(r"C:\mud\daftjunk\quow\mudlet\assets")
new_dir = Path(r"C:\mud\daftjunk\quow\cowbar\maps")
for path in sorted(new_dir.glob("*.png")):
    other = old_dir / path.name
    im = Image.open(path)
    if not other.exists():
        print("NEWIMG", path.name, im.size)
        continue
    prev = Image.open(other)
    if prev.size != im.size or other.stat().st_size != path.stat().st_size:
        print("DIFF", path.name, prev.size, other.stat().st_size, "->", im.size, path.stat().st_size)

print("=== new map room counts ===")
for map_id, count in b.execute("SELECT map_id, COUNT(*) FROM rooms GROUP BY map_id ORDER BY map_id"):
    old_count = a.execute("SELECT COUNT(*) FROM rooms WHERE map_id=?", (map_id,)).fetchone()[0]
    if old_count != count:
        print(map_id, old_count, "->", count)

a.close()
b.close()
