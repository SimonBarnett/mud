"""Walk the saved Short Street to Bacchus list. One printed exit at a time."""
import hunt_loop as h

STEPS = [
    "east", "east", "east", "east", "northeast",
    "east", "east", "east", "east", "east", "northeast",
    "east", "east", "northeast", "east", "east", "northeast",
    "northwest", "northwest", "northwest",
    "southwest", "southwest", "northwest",
]
SKIP = ("priest", "pious", "believ", "preach", "watch", "guard", "assassin", "hatchett", "rixacardo", "bacchus")


def brief(room: str) -> str:
    text = " ".join(h.plain(room).split())
    low = text.lower()
    at = low.rfind(">>")
    if at >= 0:
        text = text[at:]
        low = text.lower()
    cut = low.find("obvious exit")
    if cut > 0:
        text = text[:cut]
    return text[-220:]


def main() -> None:
    for n, step in enumerate(STEPS, start=1):
        room = h.latest_room(h.console())
        if h.still_fighting(h.console()[-2000:]):
            print("FIGHTING")
            return
        exits = h.exits_of(room)
        ids = h.living_ids(room)
        if ids and not any(word in ids[0].lower() for word in SKIP):
            h.fight_room(room)
            room = h.latest_room(h.console())
            exits = h.exits_of(room)
        elif ids:
            print("skip", ids[0])
        if step not in exits:
            print(f"HALT {n} missing {step} exits={exits}")
            print(brief(room))
            return
        h.send(step)
        room = h.latest_room(h.console())
        print(f"{n} {step} -> {h.exits_of(room)}")
        print(brief(room))
        low = brief(room).lower()
        if "sergeant bacchus" in low or "training area" in low and "bacchus" in low:
            print("BACCHUS")
            return
    print("DONE")


if __name__ == "__main__":
    main()
