"""Back from Endless to the Zephire/Whilom corner, then north into the shop."""
import _circhunt
import _wayhunt as w


def shop(low: str) -> bool:
    return any(word in low for word in ("second hand", "second-hand", "general store", "mrs green", "pohs dnah", "dnoces"))


def choose(low: str, found: list[str], back: str) -> str:
    if "endless" in low:
        order = ("south", "southwest", "southeast", "west")
    elif "lobbin" in low and "whilom" in low:
        order = ("west", "northwest")
    elif "whilom" in low:
        order = ("west", "northwest")
    elif "zephire" in low and "whilom" in low:
        order = ("north", "northwest")
    elif "zephire" in low:
        order = ("north", "northwest", "northeast", "west")
    else:
        order = ("south", "southwest", "west", "northwest")
    for direction in order:
        if direction in found and direction != back:
            if direction == "east" and "restaurant" in low:
                continue
            return direction
    return ""


def main() -> None:
    steps = w.load()
    last = "northeast"
    for _ in range(22):
        body = w.room()
        low = body.lower()
        if "obvious exit" not in low:
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        low = w.room().lower()
        if shop(low):
            door = "south" if "south" in found else ""
            if door:
                w.h.send(door)
                _circhunt.sell_loot()
                print("SOLD", flush=True)
                print("HIT zephire store")
                return
        back = w.h.BACK.get(last, "")
        choice = choose(low, found, back)
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = w.room_note()
        steps.append((choice, got))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "zephire" in w.room().lower() and "whilom" in w.room().lower():
            print("ON zephire", flush=True)
    print("FAULT zephire store not reached")


if __name__ == "__main__":
    main()
