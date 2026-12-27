"""Southeast and south off Whilom, then southwest on Endless to Hubwards Gate."""
import _wayhunt as w

FIRST = ["southeast", "southeast", "south"]


def here() -> str:
    text = w.h.plain(w.h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def main() -> None:
    steps = w.load()
    last = "east"
    queued = list(FIRST)
    for _ in range(16):
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        low = room.lower()
        if "hubwards gate" in low and "in the distance" not in low and "to the southeast is the hubwards" not in low:
            print("HIT hubwards")
            return
        state = w.hunt_here()
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        found = w.h.exits_of(room)
        low = room.lower()
        if queued:
            choice = queued.pop(0)
        elif "to the southeast is the hubwards" in low and "southeast" in found:
            choice = "southeast"
        else:
            back = w.h.BACK.get(last, "")
            choice = next((d for d in ("southwest", "south", "west") if d in found and d != back), "")
        if choice not in found:
            print(f"FAULT missing {choice} {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = here()
        if "cabbage field" in got.lower():
            print("FAULT cabbage")
            return
        steps.append((choice, " ".join(got.split())[:180]))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "hubwards gate" in got.lower() and "in the distance" not in got.lower() and "to the southeast is the hubwards" not in got.lower():
            print("HIT hubwards")
            return
    print("FAULT hubwards not reached")


if __name__ == "__main__":
    main()
