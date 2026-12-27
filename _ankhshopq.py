import disc_db
import daftjunk_minimap as m

# named rooms near Filigree
for r in m.rooms("Ankh-Morpork"):
    name = str(r.get("name") or "")
    if any(w in name.lower() for w in ("filigree", "quaint", "general", "drum", "krazz", "shelox")):
        print(r)

print("--- shop links ---")
from pathlib import Path
html = Path(r"C:\mud\daftjunk\shop_links_Ankh-Morpork.html").read_text(encoding="utf-8", errors="replace")
low = html.lower()
for key in ("filigree", "quaint", "general store", "drum"):
    at = 0
    n = 0
    while n < 8:
        i = low.find(key, at)
        if i < 0:
            break
        print(key, html[max(0, i-80):i+120].replace("\n", " "))
        at = i + len(key)
        n += 1

conn = disc_db.connect()
cur = conn.cursor()
cur.execute("SELECT TOP 20 name, x, y, kind FROM dbo.daftjunk_room WHERE map_name='Ankh-Morpork' AND (name LIKE '%filigree%' OR name LIKE '%quaint%' OR name LIKE '%general%')")
print("DB", cur.fetchall())
