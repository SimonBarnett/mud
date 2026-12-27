"""Leave the clothes shop, sip if under half, then east toward Kicklebury."""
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
    room = look()
    low = room.lower()
    if "price tags" in low or w.h.exits_of(room) == ["north"]:
        w.h.send("north")
        print("north out", flush=True)
    chunk = w.h.send("score", timeout=20)
    pair = w.h.hp_pair(w.h.console()[-2000:])
    if pair and pair[0] * 2 < pair[1]:
        w.h.send("sip waterskin")
        print(f"sip {pair[0]}/{pair[1]}", flush=True)
    steps = w.load()
    last = "south"
    for _ in range(8):
        room = look()
        if "kicklebury" in room.lower() and "distance" not in room.lower():
            print("HIT kicklebury")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        back = w.h.BACK.get(last, "")
        if "shop" in low and "south" in found:
            found = [d for d in found if d != "south"]
        choice = ""
        if "kicklebury" in low and "east" in found and "distance" in low and back != "east":
            choice = "east"
        elif "continues to the east" in low and "east" in found and back != "east":
            choice = "east"
        else:
            for direction in ("east", "southeast"):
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
        if "kicklebury street" in got.lower() and "distance" not in got.lower():
            print("HIT kicklebury")
            return
    print("FAULT kicklebury not reached")


if __name__ == "__main__":
    main()
