"""Leave the takeaway and follow Quirm Street east to Hartley's."""
import _circhunt as sell
import _wayhunt as w


def here() -> str:
    text = w.h.plain(w.h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def look() -> str:
    room = here()
    if "obvious exit" not in room.lower():
        w.h.send("look")
        room = here()
    return room


def inside(low: str) -> bool:
    return "hartley" in low and "street" not in low


def choose(low: str, found: list[str], last: str) -> str:
    back = w.h.BACK.get(last, "")
    if "take away" in low or "takeaway" in low or "curry" in low:
        return "east" if "east" in found else ""
    if "hartley" in low or "general store" in low:
        if "north" in found and back != "north":
            return "north"
    if "takeaway" in low and "west" in found:
        found = [d for d in found if d != "west"]
    if "quirm street" in low and "east" in found and back != "east":
        return "east"
    if "cheap street" in low:
        for direction in ("north", "northwest", "west", "northeast"):
            if direction in found and direction != back and direction != "south":
                if "house" in low and direction == "south":
                    continue
                return direction
    for direction in ("east", "northeast", "north"):
        if direction in found and direction != back:
            return direction
    return ""


def main() -> None:
    steps = w.load()
    last = "west"
    for _ in range(14):
        room = look()
        if inside(room.lower()):
            sell.sell_loot()
            print("SOLD")
            return
        state = "shop" if "curry" in room.lower() else w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        choice = choose(low, found, last)
        if not choice or choice not in found:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = here()
        steps.append((choice, " ".join(got.split())[:180]))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if inside(got.lower()):
            sell.sell_loot()
            print("SOLD")
            return
    print("FAULT hartley not reached")


if __name__ == "__main__":
    main()
