"""Leave the map shop and follow Losing Street east. Do not re-enter the shop."""
import re
import _wayhunt as w

DIRS = (
    "northeast", "northwest", "southeast", "southwest",
    "north", "south", "east", "west",
)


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


def choose(low: str, found: list[str], last: str) -> str:
    back = w.h.BACK.get(last, "")
    if "cynthia" in low or "stop losing your way" in low:
        return "south" if "south" in found else ""
    if "door leading into a shop" in low or "map shop" in low:
        found = [d for d in found if d != "north"]
    if "losing street leads east" in low and "east" in found and back != "east":
        return "east"
    for direction in DIRS:
        if direction not in found or direction == back:
            continue
        if direction == "north" and "shop" in low:
            continue
        if re.search(rf"to the {direction}\b", low):
            return direction
    for direction in ("east", "northeast", "north"):
        if direction in found and direction != back and not (direction == "north" and "shop" in low):
            return direction
    return ""


def main() -> None:
    steps = w.load()
    last = "north"
    for _ in range(12):
        room = look()
        low = room.lower()
        if "hartley" in low:
            print("HIT mincing")
            return
        state = "shop" if "cynthia" in low else w.hunt_here()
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
    print("FAULT mincing not reached")


if __name__ == "__main__":
    main()
