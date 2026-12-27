"""Leave the shed. Follow Upper Broadway to Endless, then the arm toward Sartorn."""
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


def hit(low: str) -> bool:
    return "widdershins gate" in low and "broadway" not in low and "toward" not in low and "towards" not in low


def main() -> None:
    steps = w.load()
    last = ""
    for _ in range(28):
        room = look()
        low = room.lower()
        if hit(low) or ("you are at the widdershins gate" in low):
            print("HIT widdershins")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        back = w.h.BACK.get(last, "")
        choice = ""
        if len(found) == 1:
            choice = found[0]
        elif "you are at the hubwards gate" in low:
            choice = "northwest" if "northwest" in found else ""
        elif "intersection of endless" in low:
            choice = "southwest" if "southwest" in found else ""
        elif "divides into turnwise" in low:
            choice = "southeast" if "southeast" in found else ""
        elif "southeast end of widdershins" in low:
            choice = "northeast" if "northeast" in found else ""
        elif "small shed" in low:
            choice = "east" if "east" in found else ""
        elif "endless street" in low:
            for direction in ("southwest", "west", "south"):
                if direction in found and direction != back:
                    choice = direction
                    break
        elif "upper broadway" in low:
            for direction in ("southeast", "south"):
                if direction in found and direction != "west":
                    choice = direction
                    break
        if choice == "east" and "cabbage" in low:
            print("FAULT cabbage")
            return
        if choice == "west" and "pub" in low:
            print("FAULT pub")
            return
        if not choice or choice not in found:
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
        if hit(got.lower()) or "you are at the widdershins gate" in got.lower():
            print("HIT widdershins")
            return
        if "curves" in got.lower() and "endless" in got.lower() and "west" in w.h.exits_of(got):
            print("HIT endless curve")
            return
    print("FAULT widdershins not reached")


if __name__ == "__main__":
    main()
