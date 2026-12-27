"""Scan the play console for Ankh-Morpork loot sales under one dollar."""
from pathlib import Path
import re
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
blob = " ".join(text.split())
by_name = {}
mixed_rows = 0
for line in re.findall(r"You sell .+? for .+?\.", blob, flags=re.I):
    parsed = h.parse_sale_line(line)
    if not parsed:
        continue
    name, count, price, names = parsed
    total = h.sale_total_pence(price)
    if total is None or not count:
        continue
    unit = total / count
    if len(names) != 1:
        mixed_rows += 1
        if unit < 100:
            print("MIXED", unit, line[:180])
        continue
    key = names[0]
    rec = by_name.setdefault(key, {"min": unit, "max": unit, "n": 0})
    rec["n"] += 1
    rec["min"] = min(rec["min"], unit)
    rec["max"] = max(rec["max"], unit)

cheap = [(n, r) for n, r in sorted(by_name.items()) if r["max"] < 100]
keep = [(n, r) for n, r in sorted(by_name.items()) if r["min"] < 100 <= r["max"]]
print("single names", len(by_name), "always under 100", len(cheap), "mixed price", len(keep), "mixed rows", mixed_rows)
for name, rec in cheap:
    print(f"CHEAP {name} min={rec['min']:.1f} max={rec['max']:.1f} n={rec['n']}")
for name, rec in keep:
    print(f"VARIES {name} min={rec['min']:.1f} max={rec['max']:.1f} n={rec['n']}")
