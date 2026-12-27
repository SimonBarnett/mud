import re

import disc_db
import hunt_loop as h

KINDS = {
    "list scrolls": "scrolls",
    "list rare": "rare",
    "list weapons": "weapons",
    "list useful items": "useful",
    "list containers": "containers",
    "list clothing": "clothing",
    "list armour": "armour",
    "list blorps": "blorps",
    "list wearable pets": "pets",
    "list faith": "faith",
}

text = h.plain(h.console())
# Drop leftover ANSI fragments that plain() missed.
text = re.sub(r"\d+(?:;\d+)*m", "", text)

saved = {}
for cmd, kind in KINDS.items():
    token = f">> '{cmd}'"
    at = text.rfind(token)
    if at < 0:
        raise SystemExit(f"missing {cmd}")
    chunk = text[at + len(token) :]
    nxt = chunk.find(">> ")
    if nxt >= 0:
        chunk = chunk[:nxt]
    items = []
    current = ""
    for raw in chunk.splitlines():
        line = " ".join(raw.split())
        if re.match(r"^[a-z]{1,3}\) ", line):
            if current:
                items.append(current)
            current = line
        elif current and line and not line.startswith(">") and "return to continue" not in line.lower():
            if line.lower().startswith(("larger ", "additional ", "scrolls ", "rare:", "weapons:", "useful ", "containers:", "clothing ", "armour", "blorps:", "wearable ", "faith:")):
                continue
            current = current + " " + line
    if current:
        items.append(current)
    saved[kind] = items
    print(kind, len(items), flush=True)
    for item in items:
        print(" ", item, flush=True)

con = disc_db.connect()
cur = con.cursor()
cur.execute(
    "DELETE FROM dbo.location_item WHERE location_id = 662 AND kind IN ({})".format(
        ",".join("?" for _ in KINDS)
    ),
    *KINDS.values(),
)
count = 0
for kind, items in saved.items():
    for item in items:
        if len(item) > 200:
            raise SystemExit(f"too long {len(item)} {item}")
        cur.execute(
            "INSERT INTO dbo.location_item (location_id, item_name, kind) VALUES (662, ?, ?)",
            item,
            kind,
        )
        count += 1
cur.execute(
    """
    UPDATE dbo.location
    SET notes = ?, updated_at = sysdatetime()
    WHERE location_id = 662
    """,
    "Shop north of the crowded Filigree Street room. Only exit backward. list shows categories; list all is rejected. Stock listed 2026-12-20. Do not street loot. More weapons from Fawkes on Phoenix, Phoenix Ave.",
)
cur.execute(
    """
    UPDATE dbo.location_item
    SET item_name = ?
    WHERE location_id = 662 AND kind = 'floor'
    """,
    "three tiny waxed paper packets",
)
con.commit()
cur.execute(
    "SELECT kind, COUNT(*) FROM dbo.location_item WHERE location_id = 662 GROUP BY kind ORDER BY kind"
)
print("SAVED", count, flush=True)
for kind, n in cur.fetchall():
    print("DB", kind, n, flush=True)
con.close()
