"""Back to the Widdershins Broadway shed exit, then stop if it is not the gate."""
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


def main() -> None:
    steps = w.load()
    last = ""
    shed = False
    for _ in range(16):
        room = look()
        low = room.lower()
        if "widdershins gate" in low and "broadway" not in low.split("widdershins gate")[0][-40:]:
            print("HIT widdershins")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        back = w.h.BACK.get(last, "")
        choice = ""
        if "small shed" in low and "southeast" in found and not shed:
            choice = "southeast"
            shed = True
        elif "divides into turnwise" in low and "southwest" in found:
            choice = "southwest"
        elif "southeast end of widdershins" in low and "west" in found:
            choice = "west"
        elif "widdershins broadway" in low:
            for direction in ("west", "northwest", "southwest"):
                if direction in found and direction != back:
                    choice = direction
                    break
        else:
            for direction in ("northwest", "north", "west"):
                if direction in found and direction != back:
                    choice = direction
                    break
        if choice in ("east",) and "cabbage" in low:
            print("FAULT cabbage")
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
        glow = got.lower()
        if "widdershins gate" in glow and "toward" not in glow and "towards" not in glow:
            print("HIT widdershins")
            return
        if shed and "small shed" not in glow and "widdershins broadway" not in glow:
            print("NOT gate")
            return
    print("FAULT widdershins not reached")


if __name__ == "__main__":
    main()
