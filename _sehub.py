"""Keep southeast on Upper Broadway until the Endless intersection. Never enter the west shop."""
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


def main() -> None:
    steps = w.load()
    for _ in range(12):
        room = look()
        low = room.lower()
        if "you are at the hubwards gate" in low:
            print("HIT hubwards again")
            return
        if "intersection of endless" in low:
            print("HIT endless junction")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        if "intersection of endless" in low:
            print("HIT endless junction")
            return
        choice = "southeast" if "southeast" in found else ""
        if not choice and "south" in found:
            choice = "south"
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
        if "intersection of endless" in glow:
            print("HIT endless junction")
            return
        if "you are at the hubwards gate" in glow:
            print("HIT hubwards again")
            return
    print("FAULT junction not reached")


if __name__ == "__main__":
    main()
