"""South off Short Street to the Widdershins Gate. Do not go north up Short Street."""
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


def choose(low: str, found: list[str]) -> str:
    if "you are at the widdershins gate" in low:
        return ""
    if "widdershins gate to the south" in low and "south" in found:
        return "south"
    if "short street" in low and "south" in found:
        return "south"
    if "south" in found and "widdershins" in low:
        return "south"
    return ""


def main() -> None:
    steps = w.load()
    for _ in range(6):
        room = look()
        low = room.lower()
        if "you are at the widdershins gate" in low or (
            "widdershins gate" in low and "outline" not in low and "proximity" not in low and "walk" not in low
        ):
            print("HIT widdershins")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        choice = choose(low, found)
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = here()
        steps.append((choice, " ".join(got.split())[:180]))
        w.save(steps)
        print(f"{len(steps)} {choice} {state}", flush=True)
        glow = got.lower()
        if "you are at the widdershins gate" in glow or (
            "widdershins gate" in glow and "outline" not in glow and "proximity" not in glow and "quite a walk" not in glow
        ):
            print("HIT widdershins")
            return
    print("FAULT widdershins not reached")


if __name__ == "__main__":
    main()
