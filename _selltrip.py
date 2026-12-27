"""Walk to Filigree and sell the backpack. Refused goods are dropped, never repacked."""
import time

import hunt_loop as h

KEEP_EXTRA = ("bottle", "lantern", "oil", "lamp")


def go(steps: list[str]) -> None:
    for step in steps:
        room = h.latest_room(h.console())
        found = h.exits_of(room)
        if step not in found:
            h.halt(f"missing {step} exits={found}")
        chunk = h.send(step)
        if "can't go" in chunk.lower() or "cannot go" in chunk.lower():
            h.halt(f"blocked {step}")


def sell_here() -> None:
    h.send("look in backpack", timeout=20)
    time.sleep(1.2)
    for name in h.backpack_items(h.console()):
        low = name.lower()
        if any(word in low for word in h.KEEP) or any(word in low for word in KEEP_EXTRA):
            h.status(f"keep {name}")
            continue
        got = h.send(f"get {name} from backpack").lower()
        if "cannot find" in got or "no match" in got or "what?" in got:
            continue
        sold = h.send(f"sell {name}").lower()
        if any(word in sold for word in h.REFUSAL):
            h.send(f"drop {name}")
            h.status(f"drop {name}")
        else:
            h.status(f"sold {name}")


def main() -> None:
    go(h.TO_SHOP[6:])
    chunk = h.send("south")
    if "can't go" in chunk.lower() or "cannot go" in chunk.lower():
        h.halt("no south shop")
    if h.loot_blocked():
        h.halt("still fighting")
    h.with_club_away(sell_here)
    h.send("north")
    h.status("done")


if __name__ == "__main__":
    main()
