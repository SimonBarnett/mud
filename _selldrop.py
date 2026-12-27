import hunt_loop as h

NAMES = (
    "scrap of paper",
    "chunky black boots",
    "lightable torch",
    "torn trousers",
    "slip of paper",
)


def offer(label: str) -> str:
    sold = h.send(f"sell {label}")
    text = sold.lower()
    if "what?" in text and not label.startswith("pair of "):
        sold = h.send(f"sell pair of {label}")
        text = sold.lower()
    return text.lower()


def sell_now() -> None:
    for label in NAMES:
        for _ in range(8):
            got = h.send(f"get {label} from backpack").lower()
            if "cannot find" in got or "no match" in got or "what?" in got:
                print("NONE", label, flush=True)
                break
            text = offer(label)
            if "you sell" in text:
                print("SOLD", label, flush=True)
                continue
            h.send(f"drop {label}")
            print("DROP", label, flush=True)
    h.send("look in backpack", timeout=20)


def main() -> None:
    if h.loot_blocked():
        raise SystemExit(2)
    h.with_club_away(sell_now)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
