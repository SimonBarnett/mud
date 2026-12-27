"""Leave Mrs Green's and walk to Hubwards Gate. Do not enter the cabbage fields."""
import _wayhunt as w

BACK = (
    "north",
    "southeast",
    "southeast",
    "south",
    "southeast",
    "east",
    "east",
    "southeast",
    "southeast",
    "south",
)


def here() -> str:
    text = w.h.plain(w.h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def main() -> None:
    steps = w.load()
    phase = "back"
    last = "south"
    for _ in range(24):
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        low = room.lower()
        if "obvious exit" not in low:
            print("FAULT no room")
            return
        if "cabbage" in low:
            print("FAULT cabbage")
            return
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
        if phase == "back" and BACK:
            choice = BACK[0]
            if choice not in found:
                print(f"FAULT missing {choice} {found}")
                return
            BACK_list = BACK[1:]
            # rebind by slicing the tuple via index on a mutable copy
            choice_rest = list(BACK)
            choice = choice_rest.pop(0)
            globals()["BACK"] = tuple(choice_rest)
        else:
            phase = "endless"
            if "to the southeast is the hubwards" in low and "southeast" in found:
                choice = "southeast"
            else:
                back = w.h.BACK.get(last, "")
                choice = next((d for d in ("southwest", "south", "west") if d in found and d != back), "")
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk) or "cabbage" in chunk.lower():
            print(f"FAULT blocked {choice}")
            return
        got = here()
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
