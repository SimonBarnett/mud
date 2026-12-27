"""Back to Widdershins Broadway and follow it southeast to the gate."""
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
    last = "north"
    for _ in range(16):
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
        if "filigree" in low:
            order = ("east",)
        elif "peasant parade" in low and "widdershins broadway" in low:
            order = ("southeast",)
        elif "peasant parade" in low:
            order = ("south", "southeast")
        elif "widdershins broadway" in low:
            order = ("southeast", "south", "southwest")
        else:
            order = ("southeast", "east", "south")
        back = w.h.BACK.get(last, "")
        choice = ""
        for direction in order:
            if direction not in found or direction == back:
                continue
            if direction == "southwest" and ("building" in low or "bank" in low):
                continue
            choice = direction
            break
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
