"""List recorded loot sales whose unit price is under one dollar."""
import disc_db

with disc_db.connect() as con:
    cur = con.cursor()
    cur.execute(
        """
        SELECT item_name, item_count, total_pence, price_text
        FROM dbo.sale_price
        WHERE total_pence IS NOT NULL AND item_count > 0
        ORDER BY item_name, sale_price_id
        """
    )
    rows = cur.fetchall()

by_name = {}
for name, count, total, price in rows:
    unit = total / count
    rec = by_name.setdefault(name, {"min": unit, "max": unit, "n": 0, "under": 0})
    rec["n"] += 1
    rec["min"] = min(rec["min"], unit)
    rec["max"] = max(rec["max"], unit)
    if unit < 100:
        rec["under"] += 1

print("rows", len(rows), "names", len(by_name))
cheap = []
mixed = []
for name, rec in sorted(by_name.items()):
    if rec["max"] < 100:
        cheap.append((name, rec))
    elif rec["min"] < 100:
        mixed.append((name, rec))

print("ALWAYS_UNDER_100", len(cheap))
for name, rec in cheap:
    print(f"  {name} min={rec['min']:.1f} max={rec['max']:.1f} n={rec['n']}")
print("SOMETIMES_UNDER_100", len(mixed))
for name, rec in mixed:
    print(f"  {name} min={rec['min']:.1f} max={rec['max']:.1f} n={rec['n']} under={rec['under']}")
