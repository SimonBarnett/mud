"""Compare live trashloot with recorded sale prices."""
from pathlib import Path
import re
import hunt_loop as h

current = Path(r"C:\mud\_nicknow.txt").read_text(encoding="utf-8")
body, _, except_bit = current.partition(" except ")
names = [part.strip() for part in body.split("&") if part.strip()]
print("current", len(names), "except", except_bit)

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
blob = " ".join(text.split())
price = {}
for line in re.findall(r"You sell .+? for .+?\.", blob, flags=re.I):
    parsed = h.parse_sale_line(line)
    if not parsed:
        continue
    name, count, price_text, sold = parsed
    total = h.sale_total_pence(price_text)
    if total is None or not count or len(sold) != 1:
        continue
    unit = total / count
    key = sold[0]
    rec = price.setdefault(key, [unit, unit])
    rec[0] = min(rec[0], unit)
    rec[1] = max(rec[1], unit)

print("ON LIST BUT SOLD AT OR OVER 100")
for name in names:
    rec = price.get(name)
    if rec and rec[1] >= 100:
        print(f"  {name} min={rec[0]:.1f} max={rec[1]:.1f}")
