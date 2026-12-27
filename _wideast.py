"""East along the Widdershins Broadway bend toward the gate."""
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
    last = "southeast"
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
        back = w.h.BACK.get(last, "")
        choice = ""
        for direction in ("east", "southeast", "south", "northeast"):
            if direction not in found or direction == back:
                continue
            if direction == "southwest" and "building" in low:
                continue
            if "carries on" in low and direction in low:
                choice = direction
                break
            if "widdershins broadway" in low and direction in low:
                choice = direction
                break
        if not choice:
            choice = next((d for d in ("east", "southeast", "south") if d in found and d != back), "")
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
