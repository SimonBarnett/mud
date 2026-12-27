"""Walk the ghost back to the corpse. No consider, no fight."""
import re
import hunt_loop as h

REV = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
    "northeast": "southwest",
    "southwest": "northeast",
    "northwest": "southeast",
    "southeast": "northwest",
}
# Moves taken after death, in order.
AWAY = [
    "southwest",
    "southwest",
    "west",
    "west",
    "southwest",
    "west",
    "west",
    "southwest",
    "west",
    "west",
]
BACK = [REV[d] for d in reversed(AWAY)]


def plain(text: str) -> str:
    return h.plain(text)


def latest() -> str:
    text = plain(h.console()[-20000:])
    return text


def exits_of(text: str) -> list[str]:
    found = list(re.finditer(r"obvious exits?: ([^.]+)\.", text, re.I))
    if not found:
        return []
    line = found[-1].group(1).lower()
    line = line.replace(" and ", ", ")
    return [p.strip() for p in line.split(",") if p.strip()]


def main() -> None:
    print("BACK", " ".join(BACK), flush=True)
    look = h.send("look", timeout=20)
    here = plain(look)
    if "corpse of barleyfold" in here.lower():
        print("ALREADY", flush=True)
        return
    for step in BACK:
        here = latest()
        exits = exits_of(here)
        print("EXITS", exits, "WANT", step, flush=True)
        if step not in exits:
            h.send("look", timeout=20)
            exits = exits_of(latest())
            print("EXITS2", exits, flush=True)
        if step not in exits:
            print("HALT missing", step, flush=True)
            return
        reply = plain(h.send(step, timeout=20))
        if "corpse of barleyfold" in reply.lower():
            print("ARRIVED", flush=True)
            print(reply[-600:], flush=True)
            return
        if "try something else" in reply.lower() or "doesn't work" in reply.lower():
            print("HALT blocked", step, flush=True)
            return
    h.send("look", timeout=20)
    here = latest()
    if "corpse of barleyfold" in here.lower():
        print("ARRIVED", flush=True)
    else:
        print("HALT no corpse", flush=True)
        print(here[-800:], flush=True)


if __name__ == "__main__":
    main()
