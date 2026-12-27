"""Sell carried junk and the backpack at the Filigree general store."""
import re
import hunt_loop as h
import _toshop

CARRY_SKIP = ("lantern", "short sword", "mace")


def carrying_names(text: str) -> list[str]:
    match = re.search(r"Carrying\s*:?\s*(.+?)(?:Your purse|Complete it|$)", text, re.S | re.I)
    if not match:
        return []
    line = re.sub(r"\s+", " ", match.group(1))
    line = re.sub(r"\(lit\)", "", line)
    line = line.replace(" and ", ", ")
    names = []
    for part in line.split(","):
        part = part.strip(" .")
        part = re.sub(r"^(a pair of |an |a |some )", "", part)
        if part:
            names.append(part)
    return names


def sell_name(name: str) -> str:
    low = name.lower()
    if any(word in low for word in CARRY_SKIP):
        h.status(f"keep {name}")
        return "keep"
    if any(word in low for word in h.KEEP) or any(word in low for word in _toshop.KEEP_EXTRA):
        h.status(f"keep {name}")
        return "keep"
    sold = h.send(f"sell {name}").lower()
    if any(word in sold for word in h.FULL):
        h.status("shop full")
        return "full"
    if "wearing" in sold:
        h.status(f"worn {name}")
        return "worn"
    if any(word in sold for word in h.REFUSAL):
        h.send(f"drop {name}")
        h.status(f"drop {name}")
        return "drop"
    if "what?" in sold or "try something else" in sold:
        h.status(f"unsold {name}")
        return "unsold"
    h.status(f"sold {name}")
    return "sold"


def main():
    _toshop.sell_here()


if __name__ == "__main__":
    main()
