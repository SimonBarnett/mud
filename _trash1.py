"""Put items that never sold for $1 onto the live trashloot nickname."""
from pathlib import Path
import re
import hunt_loop as h

SKIP_BITS = (" and ", "because it's stolen")
KEEP_OVER = set()


def forms(name: str) -> set[str]:
    key = h.loot_key(name)
    out = {key}
    if key.endswith("s") and not key.endswith("ss"):
        out.add(key[:-1])
    else:
        out.add(key + "s")
    return {item for item in out if item}


def sale_ranges() -> dict[str, list[float]]:
    text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
    blob = " ".join(text.split())
    price: dict[str, list[float]] = {}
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
    return price


def related_max(name: str, price: dict[str, list[float]]) -> float | None:
    found = [price[form][1] for form in forms(name) if form in price]
    return max(found) if found else None


def main() -> None:
    current = h.trashloot_text()
    if not current:
        raise SystemExit("trashloot unread")
    body, _, except_bit = current.partition(" except ")
    names = [part.strip() for part in body.split("&") if part.strip()]
    price = sale_ranges()

    kept = []
    removed = []
    for name in names:
        top = related_max(name, price)
        if top is not None and top >= 100:
            removed.append(name)
            continue
        if name not in kept:
            kept.append(name)

    added = []
    for name, rec in sorted(price.items()):
        if any(bit in name for bit in SKIP_BITS):
            continue
        if h.is_coin(name):
            continue
        top = related_max(name, price)
        if top is None or top >= 100:
            continue
        if name not in kept:
            kept.append(name)
            added.append(name)

    # These sold under $1, so the old except clause would keep packing them.
    except_keep = []
    for name in [part.strip() for part in except_bit.split("&") if part.strip()]:
        top = related_max(name, price)
        if top is not None and top >= 100:
            except_keep.append(name)
        elif name not in kept:
            kept.append(name)
            added.append(name)

    tail = f" except {'&'.join(except_keep)}" if except_keep else ""
    command = f"nickname {'&'.join(kept)}{tail} as trashloot"
    print("REMOVED", ", ".join(removed) or "-")
    print("ADDED", len(added))
    print("COUNT", len(kept))
    print("CMDLEN", len(command))
    print("EXCEPT", "&".join(except_keep) or "-")
    if len(command) > 4000:
        raise SystemExit("nickname command too long")
    reply = h.send(command, timeout=25)
    checked = h.trashloot_text()
    print("READLEN", len(checked))
    missing = [name for name in added if name not in checked.lower()]
    still = [name for name in removed if name in checked.lower().split(" except ")[0]]
    print("MISSING", ", ".join(missing) or "-")
    print("STILL_REMOVED", ", ".join(still) or "-")
    print("HAS_EXCEPT", " except " in checked.lower())
    if "ripped shirt" in checked.lower().split(" except ")[0]:
        print("RIPPED_STILL_LISTED")
    print(checked)


if __name__ == "__main__":
    main()
