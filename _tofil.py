"""From Holofernes and Pleaders to the Filigree general store, then sell."""
import _circhunt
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


def choose(low: str, found: list[str]) -> str:
    low = " ".join(low.split())
    if "quaint store" in low and "counter" in low and found == ["north"]:
        return ""
    if "brass bridge" in low and ("you are on" in low or "standing on the brass" in low):
        return ""
    if "outside the mended drum" in low or "just outside the mended drum" in low:
        return "east" if "east" in found else ""
    if "filigree" in low and "south" in found and ("quaint" in low or "general store" in low):
        if "to the south" in low or "south is" in low:
            return "south"
    if "filigree" in low and "east" in found and "mended drum" in low:
        return "east"
    if "filigree street" in low and "east" in found:
        return "east"
    if "minger way leads south" in low and "south" in found:
        return "south"
    if "can't go west" in low and "south" in found:
        return "south"
    if "towards the mended drum" in low and "west" in found and "can't go west" not in low:
        return "west"
    if "flood walk" in low and "continues northeast and west" in low and "west" in found:
        return "west"
    if "flood walk" in low and "southwest" in found:
        return "southwest"
    if "flood walk" in low and "west" in found and "mended drum" not in low:
        return "west"
    if "brass" in low and "flood" in low and "southwest" in found:
        return "southwest"
    if "baskets" in low or "wicker" in low:
        return "southeast" if "southeast" in found else ""
    if "just southwest of here is lower broadway" in low and "southwest" in found:
        return "southwest"
    if "leads southwest" in low and "southwest" in found and "intersection" in low:
        return "southwest"
    if "pleaders" in low and "southeast" in found and "alongside the river" in low:
        return "southeast"
    if "pleaders" in low and "southeast" in found and "just off to the north" in low:
        return "southeast"
    if "pleaders" in low and "south" in found and "holofernes" not in low:
        return "south"
    if "holofernes" in low and "pleaders" in low and "south" in found:
        return "south"
    return ""


def main() -> None:
    steps = w.load()
    for _ in range(18):
        room = look()
        low = room.lower()
        found = w.h.exits_of(room)
        if "quaint store" in low and "counter" in low and found == ["north"]:
            print("HIT store")
            _circhunt.sell_loot()
            print("SOLD")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        choice = choose(room.lower(), found)
        if not choice or choice not in found:
            print(f"FAULT no street {found} :: {' '.join(room.lower().split())[:220]}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"HALT {choice}")
            return
        got = here()
        steps.append((choice, " ".join(got.split())[:180]))
        w.save(steps)
        print(f"{len(steps)} {choice} {state}", flush=True)
    print("FAULT store not reached")


if __name__ == "__main__":
    main()
