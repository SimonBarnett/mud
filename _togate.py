"""Leave Sartorn west, then southeast toward the Widdershins Gate. Do not re-enter the shop."""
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
    if "al sartorn" in low or ("scabbard" in low and found == ["west"]):
        return "west"
    if "widdershins" in low and "southeast" in found and back != "southeast":
        return "southeast"
    for direction in DIRS:
        if direction not in found or direction == back:
            continue
        if direction == "east" and "scabbard" in low:
            continue
        if direction == "west" and "limping" in low:
            continue
        if re.search(rf"to the {direction}\b", low) or re.search(rf"{direction}wards\b", low):
            return direction
    for direction in ("southeast", "south", "east"):
        if direction in found and direction != back and not (direction == "east" and "scabbard" in low):
            return direction
    return ""


def main() -> None:
    steps = w.load()
    last = ""
    for _ in range(22):
        room = look()
        low = room.lower()
        if "you are at the widdershins gate" in low:
            print("HIT widdershins")
            return
        state = "shop" if "al sartorn" in low else w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        if "you are at the widdershins gate" in low:
            print("HIT widdershins")
            return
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
        if "you are at the widdershins gate" in got.lower():
            print("HIT widdershins")
            return
    print("FAULT widdershins not reached")


if __name__ == "__main__":
    main()
