"""Southeast down the rest of Lower Broadway. Stop at the shop or the bridge."""
import hunt_loop as h

DIRS = ("northeast", "northwest", "southeast", "southwest", "north", "south", "east", "west")


def low_of(text: str) -> str:
    return " ".join(h.plain(text).lower().split())


def main() -> None:
    room = h.send("look", timeout=20)
    seen = set()
    for n in range(8):
        low = low_of(room)
        found = h.exits_of(room)
        print(n, found, low[:170])
        if "brass bridge" in low and "lower broadway" not in low:
            print("BRIDGE")
            return
        if ("showcase" in low or "glass counter" in low) and (
            "burleigh" in low or "stronginthearm" in low
        ):
            print("ARRIVED")
            return
        at = max(low.find("burleigh"), low.find("stronginthearm"))
        if at >= 0:
            before = low[max(0, at - 50):at]
            for direction in DIRS:
                if direction in found and direction in before:
                    room = h.send(direction, timeout=25)
                    print("ARRIVED", low_of(room)[:160])
                    return
        if "southeast" not in found or "brass bridge" in low and "on the brass" in low:
            print("STOP")
            return
        if low[:120] in seen:
            print("LOOP")
            return
        seen.add(low[:120])
        print("-> southeast")
        room = h.send("southeast", timeout=25)
        if "brass bridge" in low_of(room) and "cross" in low_of(room):
            print("BRIDGE", low_of(room)[:140])
            return


if __name__ == "__main__":
    main()
