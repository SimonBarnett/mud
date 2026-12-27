"""From the Endless/Upper Broadway junction, follow Endless away from Hubwards."""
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
    return "you are at the widdershins gate" in low or (
        "widdershins gate" in low and "toward" not in low and "towards" not in low and "broadway" not in low
    )


def main() -> None:
    steps = w.load()
    last = ""
    for _ in range(24):
        room = look()
        low = room.lower()
        if hit(low):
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
        if hit(low):
            print("HIT widdershins")
            return
        choice = ""
        if "you are at the hubwards gate" in low:
            choice = "northwest"
        elif "intersection of endless" in low and "southwest" in found:
            choice = "southwest"
        else:
            for direction in ("southwest", "west", "south", "southeast"):
                if direction not in found or direction == back:
                    continue
                if direction == "west" and "pub" in low:
                    continue
                if direction == "southeast" and "hubwards gate" in low and "you are at" not in low:
                    continue
                if direction == "east" and "cabbage" in low:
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
        if hit(got.lower()):
            print("HIT widdershins")
            return
        if "scabbard" in got.lower() or "sartorn" in got.lower():
            print("HIT sartorn street")
            return
    print("FAULT widdershins not reached")


if __name__ == "__main__":
    main()
