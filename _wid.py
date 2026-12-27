"""Leave Hubwards Gate northwest and walk toward Widdershins Gate. Never go east into the fields."""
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
        if "cabbage field" in low and "northwest" in found:
            choice = "northwest"
        else:
            choice = ""
            for direction in ("north", "northwest", "west", "northeast", "southwest"):
                if direction in found and f"widdershins" in low and direction in low:
                    choice = direction
                    break
            if not choice:
                back = w.h.BACK.get(last, "")
                for direction in ("north", "northwest", "northeast"):
                    if direction not in found or direction == back or direction == "east":
                        continue
                    if direction == "west" and "pub" in low:
                        continue
                    choice = direction
                    break
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk) or "cabbage field" in chunk.lower() and "you are at the hubwards" not in chunk.lower():
            if "cabbage field" in here().lower() and "you are at the hubwards" not in here().lower():
                print("FAULT cabbage")
                return
        got = here()
        if "cabbage field" in got.lower() and "you are at the hubwards" not in got.lower() and "east to get to the cabbage" not in got.lower():
            print("FAULT cabbage")
            return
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
