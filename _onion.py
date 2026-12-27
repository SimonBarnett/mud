"""North off the Widdershins Gate, west along Endless to the Onion Gate. Do not enter Limping Gate or leave the city."""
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


def onion(low: str) -> bool:
    return "onion gate" in low and "toward" not in low and "towards" not in low


def choose(low: str, found: list[str], last: str) -> str:
    back = w.h.BACK.get(last, "")
    if "widdershins gate of ankh-morpork" in low:
        return "north" if "north" in found else ""
    if "limping gate" in low and "you are at the limping" not in low:
        if "northwest" in found and back != "northwest":
            return "northwest"
        if "west" in found and back != "west":
            return "west"
    if "scabbard" in low and "east" in found:
        found = [d for d in found if d != "east"]
    for direction in ("west", "northwest", "southwest"):
        if direction not in found or direction == back:
            continue
        if direction == "southwest" and "limping" in low:
            continue
        if direction == "south" and "mountain" in low:
            continue
        return direction
    return ""


def main() -> None:
    steps = w.load()
    last = ""
    for _ in range(20):
        room = look()
        if onion(room.lower()):
            print("HIT onion")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        if onion(low):
            print("HIT onion")
            return
        choice = choose(low, found, last)
        if choice == "south" and ("mountain" in low or "widdershins gate of" in low):
            print("FAULT mountains")
            return
        if choice == "southwest" and "limping gate" in low and "you are at the limping" in low:
            print("FAULT limping")
            return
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
        if onion(got.lower()):
            print("HIT onion")
            return
    print("FAULT onion not reached")


if __name__ == "__main__":
    main()
