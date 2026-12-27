"""Out of the bakery, north to God Street, then east toward Short Street."""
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


def choose(low: str, found: list[str], last: str) -> str:
    low = " ".join(low.split())
    back = w.h.BACK.get(last, "")
    if "short street" in low and "north" in found and "south" in found and len(found) == 2:
        if "main bar" not in low and "you are in the mended drum" not in low:
            return "north"
    if "baking bread" in low or "white hat" in low:
        return "west" if "west" in found else ""
    # Baker north of God is the wrong arm; Filigree is a later stop.
    if "baker street" in low and "filigree" in low and "south" in found and back != "south":
        return "south"
    if "baker street" in low and "southeast" in found and "north" in found and "god street" not in low and back != "southeast":
        return "southeast"
    if "east of short street" in low and "west" in found and back != "west":
        return "west"
    if "directly to the west" in low and "short street" in low and "west" in found and back != "west":
        return "west"
    if found == ["east", "west"] or found == ["west", "east"]:
        if "short" in low and "west" != back:
            return "west"
    if "no right to enter" in low:
        found = [d for d in found if d != "south"]
    if "intersection of god street and baker" in low and "west" in found and back != "west":
        return "west"
    if "god street" in low and "leads northeast" in low and "west" in found and back != "west":
        return "west"
    if "both down god street" in low and "west" in found and back != "west":
        return "west"
    if "junction of widdershins broadway and god" in low and "west" in found and back != "west":
        return "west"
    if "coachyard" in low or "fence with a gate" in low:
        if "west" in found and back != "west":
            return "west"
    if "living area" in low or "lavishly furnished" in low or "spiral staircase" in low:
        return "south" if "south" in found else ""
    if "it's dark" in low and "southwest" in found and back != "southwest":
        return "southwest"
    if "it's dark" in low and "west" in found and back != "west":
        return "west"
    if "god street" in low and "southwest" in found and "house to the south" in low and back != "southwest":
        return "southwest"
    if "widdershins broadway" in low and "northeast" in found and back != "northeast":
        return "northeast"
    if "eastern end of god street" in low and "southwest" in found and back != "southwest":
        return "southwest"
    if "blood alley" in low:
        if "northwest" in found and back != "northwest":
            return "northwest"
        found = [d for d in found if d != "north"]
    if "western end of filigree" in low and "west" in found:
        return "west"
    if "cheapside" in low and "filigree" in low and "north" in found:
        return "north"
    if "filigree" in low and "west" in found and "mended drum" in low and "to the east" in low:
        return "west"
    if "filigree street" in low and "west" in found and "cheapside" not in low:
        if "shop to the west" not in low and "door to the west" not in low:
            return "west"
    if "filigree" in low and "west" in found and "east" in found and "north" in found and "smithy" in low:
        return "west"
    if "outside the mended drum" in low or "just outside the mended drum" in low:
        if "west" in found and back != "west":
            return "west"
        return ""
    if "mended drum" in low and ("main bar" in low or "you are in" in low):
        return ""
    for phrase, direction in (
        ("continues east", "east"),
        ("goes east", "east"),
        ("charges east", "east"),
        ("leads east", "east"),
    ):
        if "god street" in low and phrase in low and direction in found and direction != back:
            if "short street" in low and direction == "east":
                continue
            if "shop" in low and "to the east" in low:
                continue
            return direction
    if "epicentre" in low and "north" in found and back != "north":
        return "north"
    if "short street" in low and "north" in found and "mended drum" not in low:
        if "pub to the north" in low or "too far to see" in low or back != "north":
            return "north"
    if "cheapside" in low and "filigree" in low and "north" in found and back != "north":
        return "north"
    if "shape of contract bridge" in low and "north" in found:
        return "north"
    if "rime" in low and "north" in found and "office" not in low and back != "north":
        return "north"
    return ""


def main() -> None:
    steps = w.load()
    last = ""
    for _ in range(14):
        room = look()
        low_room = " ".join(room.lower().split())
        if (
            "contract bridge" in low_room
            and "shape of" not in low_room
            and "further to the north" not in low_room
            and "towards" not in low_room
            and "make out" not in low_room
        ):
            print("HIT contract")
            return
        state = "shop" if "baking" in room.lower() else w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        choice = choose(low, found, last)
        if not choice or choice not in found:
            print(f"FAULT no street {found} :: {' '.join(low.split())[:240]}")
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
    print("FAULT contract not reached")


if __name__ == "__main__":
    main()
