"""Southwest along Peasant Parade to Widdershins Broadway, then southeast to the gate."""
import _wayhunt as w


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
    for _ in range(14):
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        low = room.lower()
        if "widdershins gate" in low and "in the distance" not in low:
            print("HIT widdershins")
            return
        state = w.hunt_here()
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        found = w.h.exits_of(room)
        low = room.lower()
        if "widdershins broadway" in low and "southeast" in found:
            order = ("southeast",)
        elif "peasant parade" in low or "pillory" in low:
            order = ("southwest", "south", "west")
        elif "widdershins broadway" in low:
            order = ("southeast", "south", "southwest")
        else:
            order = ("southwest", "southeast", "south")
        back = w.h.BACK.get(last, "")
        choice = next((d for d in order if d in found and d != back and d != "northeast"), "")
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
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "widdershins gate" in got.lower() and "in the distance" not in got.lower():
            print("HIT widdershins")
            return
    print("FAULT widdershins not reached")


if __name__ == "__main__":
    main()
