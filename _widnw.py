"""Leave the bank and follow Widdershins Broadway northwest to the gate."""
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
    last = "southwest"
    for _ in range(16):
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        low = room.lower()
        if "widdershins gate" in low and "in the distance" not in low:
            print("HIT widdershins")
            return
        if len(w.h.exits_of(room)) == 1 and "bank" in low:
            w.h.send(w.h.exits_of(room)[0])
            print("out", flush=True)
            last = "southwest"
            continue
        state = w.hunt_here()
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        found = w.h.exits_of(room)
        low = room.lower()
        if "bank" in low and len(found) == 1:
            choice = found[0]
        else:
            back = w.h.BACK.get(last, "")
            choice = ""
            for direction in ("northwest", "north", "west", "southwest"):
                if direction not in found or direction == back:
                    continue
                if direction == "southwest" and ("building" in low or "bank" in low):
                    continue
                if direction == "northwest" and "embassy" in low:
                    choice = direction
                    break
                if "widdershins broadway" in low and direction in low:
                    choice = direction
                    break
            if not choice:
                for direction in ("northwest", "north", "west"):
                    if direction in found and direction != back:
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
