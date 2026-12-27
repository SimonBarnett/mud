"""Sell the torches, licence, and slip. Drop a refusal. Inside the store."""
import hunt_loop as h

NAMES = (
    "lightable torches",
    "cardboard thieves' guild licence",
    "slip of paper",
)


def sell_now() -> None:
    for name in NAMES:
        got = h.send(f"get {name} from backpack").lower()
        if "cannot find" in got or "no match" in got:
            h.status("miss " + name)
            continue
        sold = h.send(f"sell {name}")
        text = sold.lower()
        if any(word in text for word in h.FULL):
            h.send(f"drop {name}")
            h.status("full, drop " + name)
            continue
        if any(word in text for word in h.REFUSAL) or "sell" in text and "you sell" not in text:
            if "you sell" in text:
                h.status("sold " + name)
            else:
                h.send(f"drop {name}")
                h.status("drop " + name)
        else:
            h.status("sold " + name)


def main() -> None:
    if h.loot_blocked():
        raise SystemExit(2)
    h.with_club_away(sell_now)
    h.status("done")


if __name__ == "__main__":
    main()
