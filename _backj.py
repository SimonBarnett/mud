"""Leave the Endless bend eastward and take the first side street."""
import _wayhunt as w

LINE = ("west", "east", "northeast", "southwest")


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
    last = ""
    for _ in range(10):
        room = look()
        low = room.lower()
        if "widdershins gate" in low and "toward" not in low and "towards" not in low:
            print("HIT widdershins")
            return
        if "scabbard" in low or "sartorn" in low:
            print("HIT sartorn street")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        back = w.h.BACK.get(last, "")
        side = [d for d in found if d not in LINE and d != back]
        if side and "curves east to the northeast" not in low:
            choice = side[0]
        else:
            choice = ""
            for direction in ("east", "northeast"):
                if direction in found and direction != back:
                    choice = direction
                    break
        if choice == "west":
            print("FAULT bend")
            return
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
        if side and "curves east to the northeast" not in low:
            print(f"HIT side {choice}")
            return
    print("FAULT no side street")


if __name__ == "__main__":
    main()
