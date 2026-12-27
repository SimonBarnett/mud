"""Finish the interrupted Filigree circuit, then keep going until the half hour."""
import time
import hunt_loop as h

# Steps of TO_SHOP[2:] still ahead of the paperboy room.
REST = [
    "northeast", "east", "east",
    "west", "west", "west", "southwest", "southwest", "west", "southwest", "west", "west",
]
LEFT = 27 * 60


def sell_now() -> None:
    h.send("look in backpack", timeout=20)
    time.sleep(1.2)
    for name in h.backpack_items(h.console()):
        if not h.sellable(name):
            continue
        got = h.send(f"get {name} from backpack").lower()
        if "cannot find" in got or "no match" in got or "not strong enough" in got:
            continue
        sold = h.send(f"sell {name}")
        low = sold.lower()
        if any(word in low for word in h.FULL):
            h.send(f"put {name} in backpack")
            h.status("shop full")
            break
        if any(word in low for word in h.REFUSAL):
            h.send(f"drop {name}")
            h.status(f"dropped {name}")
    h.send("bury all")


def sell_and_bury() -> None:
    chunk = h.send("south")
    if "can't go" in chunk.lower() or "cannot go" in chunk.lower():
        h.halt("no south shop")
    if h.loot_blocked():
        h.halt("still fighting")
    h.with_club_away(sell_now)
    h.send("north")


def circuit() -> None:
    h.walk(h.TO_TRAINER[:24])
    h.walk(h.TO_SHOP[2:])
    h.walk(list(h.DRUM_LOOP))
    sell_and_bury()


def main() -> None:
    deadline = time.monotonic() + LEFT
    h.walk(REST)
    h.walk(list(h.DRUM_LOOP))
    sell_and_bury()
    passes = 1
    while time.monotonic() < deadline:
        passes += 1
        h.status(f"pass {passes}")
        circuit()
    h.status(f"time up after {passes} passes")


if __name__ == "__main__":
    main()
