"""Isle of Gods: Brewer, Gods' Collar, King's Way, then New Bridge to Holofernes."""
import _wayhunt as w

STEPS = ("east", "east")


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
    for step in STEPS:
        room = look()
        low = " ".join(room.lower().split())
        if "middle of new bridge" in low:
            pass
        if "showcase" in low or "glass counter" in low or "weapon shelf" in low:
            print("FAULT burleigh")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        if step not in found:
            print(f"FAULT {step} not in {found}")
            return
        chunk = w.h.send(step)
        if w.blocked(chunk):
            print(f"HALT {step}")
            return
        got = here()
        steps.append((step, " ".join(got.split())[:180]))
        w.save(steps)
        print(f"{len(steps)} {step} {state}", flush=True)
        if "showcase" in got.lower() or "glass counter" in got.lower():
            print("FAULT burleigh")
            return
    room = look()
    if "holofernes" in room.lower():
        print("HIT holofernes")
        return
    print("DONE")


if __name__ == "__main__":
    main()
