"""From this Kicklebury bend to Sartorn. Never repeat a step that returns to a seen room."""
import hunt_loop as h

SKIP = ("troll", "plaque", "note", "sign", "pole", "lamp", "sartorn")
ORDER = ("southwest", "south", "southeast", "east", "west", "north", "northeast", "northwest")


def signature(text: str) -> str:
    low = " ".join(h.plain(text).lower().split())
    low = low.split(">> ", 1)[-1]
    at = low.rfind("obvious exit")
    head = low[:at] if at >= 0 else low
    for cut in ("it is a ", "there are ", "a street lamp", "a poor ", "a watch"):
        head = head.split(cut)[0]
    return " ".join(head.split())[-120:]


def fight(room: str) -> None:
    if h.still_fighting(h.since_move(h.console())):
        ids = h.living_ids(room) or ["beggar"]
        h.wait_kill(ids[0].split()[-1], h.since_move(h.console()))
        h.sheathe_cutlasses()
        h.loot_corpse()
        return
    ids = h.living_ids(room)
    if not ids:
        return
    name = ids[0].lower()
    if any(word in name for word in SKIP):
        h.status(f"skip {name.split()[-1]}")
        return
    h.fight_room(room)


def main() -> None:
    room = h.send("look", timeout=20)
    seen: set[str] = set()
    banned: dict[str, set[str]] = {}
    backs = 0
    for n in range(26):
        low = h.plain(room).lower()
        if "sartorn and son" in low:
            print("ARRIVED")
            h.status("ARRIVED sartorn")
            return
        fight(h.latest_room(h.console()))
        room = h.latest_room(h.console())
        here = signature(room)
        seen.add(here)
        found = h.exits_of(room)
        low = h.plain(room).lower()
        if "limping gate" in low and "east" in found and "east" not in banned.get(here, set()):
            use = "east"
        elif "scabbard" in low and "east" in found and "store" not in low and "east" not in banned.get(here, set()):
            use = "east"
        else:
            choices = [item for item in ORDER if item in found and item not in banned.get(here, set())]
            straight = ""
            if "runs straight to the southwest" in low and "southwest" in choices:
                straight = "southwest"
            elif "runs straight to the south" in low and "south" in choices:
                straight = "south"
            use = straight or (choices[0] if choices else "")
            if not use:
                h.halt(f"stuck exits={found}")
        moved = h.send(use, timeout=25)
        arrived = signature(moved)
        print(n + 1, use)
        print(" ", arrived[:130])
        if "what?" in moved.lower() or "can't go" in moved.lower():
            h.halt(f"blocked {use}")
        if arrived in seen:
            backs += 1
            banned.setdefault(here, set()).add(use)
            print("  returned")
            if backs >= 2:
                h.halt("loop")
            room = moved
            continue
        backs = 0
        room = moved
    h.halt("too many")


if __name__ == "__main__":
    main()
