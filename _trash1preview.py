"""Preview the $1 trashloot nickname without sending it."""
import _trash1 as t

current = t.h.trashloot_text()
body, _, except_bit = current.partition(" except ")
names = [part.strip() for part in body.split("&") if part.strip()]
price = t.sale_ranges()
kept = []
removed = []
for name in names:
    top = t.related_max(name, price)
    if top is not None and top >= 100:
        removed.append(name)
        continue
    if name not in kept:
        kept.append(name)
added = []
for name, rec in sorted(price.items()):
    if any(bit in name for bit in t.SKIP_BITS) or t.h.is_coin(name):
        continue
    top = t.related_max(name, price)
    if top is None or top >= 100:
        continue
    if name not in kept:
        kept.append(name)
        added.append(name)
for name in [part.strip() for part in except_bit.split("&") if part.strip()]:
    top = t.related_max(name, price)
    if (top is None or top < 100) and name not in kept:
        kept.append(name)
        added.append(name)
command = f"nickname {'&'.join(kept)} as trashloot"
print("REMOVED", removed)
print("ADDED", added)
print("COUNT", len(kept), "CMDLEN", len(command))
