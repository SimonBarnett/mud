"""East on Endless. South at the wall house is the door. Do not enter it."""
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
    if "livingroom" in low:
        return "out" if "out" in low else ""
    if "house" in low:
        found = [d for d in found if d != "south"]
    if ("scabbard" in low or "sartorn" in low) and "southeast" in found:
        return "southeast"
    if "continues to the east" in low and "east" in found and back != "east":
        return "east"
    for direction in DIRS:
        if direction not in found or direction == back:
            continue
        if re.search(rf"to the {direction}\b", low):
            return direction
    for direction in ("east", "northeast", "southeast"):
        if direction in found and direction != back:
            return direction
    return ""


def main() -> None:
    steps = w.load()
    last = "northeast"
    for _ in range(16):
        room = look()
        low = room.lower()
        if "you are at the widdershins gate" in low:
            print("HIT widdershins")
            return
        state = "street" if "livingroom" in low else w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        choice = choose(low, found, last)
        if not choice or (choice != "out" and choice not in found):
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = here()
        steps.append((choice, " ".join(got.split())[:180]))
        w.save(steps)
        if choice in w.h.BACK:
            last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "you are at the widdershins gate" in got.lower():
            print("HIT widdershins")
            return
    print("FAULT widdershins not reached")


if __name__ == "__main__":
    main()
