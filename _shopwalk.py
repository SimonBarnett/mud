"""Walk printed exits, then list a shop and report steel, greaves, and gauntlets."""
import sys
import hunt_loop as h

DIRS = {
    "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
    "up", "down", "out", "in", "backward",
}


def room_now() -> str:
    return h.plain(h.latest_room(h.console_tail()))


def exits_now(room: str) -> list[str]:
    found = h.exits_of(room)
    low = " ".join(room.lower().split())
    at = low.rfind("obvious exit")
    blob = low[at:] if at >= 0 else ""
    for extra in ("backward", "out", "in", "leave"):
        if extra in blob and extra not in found:
            found.append(extra)
    return found


def step(direction: str) -> str:
    room = room_now()
    if "obvious exit" not in room.lower():
        room = h.plain(h.send("look", timeout=20))
    exits = exits_now(room)
    if direction not in exits:
        room = h.plain(h.send("look", timeout=20))
        exits = exits_now(room)
    if direction not in exits:
        # A closed door can hide the exit until it is opened.
        opened = h.plain(h.send(f"open {direction} door", timeout=12))
        print("OPEN", direction, " ".join(opened.split())[-120:])
        room = h.plain(h.send("look", timeout=20))
        exits = exits_now(room)
    if direction not in exits:
        print("HALT", direction, exits)
        print(" ".join(room.split())[-220:])
        raise SystemExit(2)
    print("STEP", direction)
    h.send(direction, timeout=25)
    room = room_now()
    if "obvious exit" not in room.lower():
        room = h.plain(h.send("look", timeout=20))
    print(" ", " ".join(room.split())[-160:])
    return room


def walk(path: list[str]) -> str:
    room = ""
    for direction in path:
        room = step(direction)
    return room


def shop_list() -> str:
    text = h.plain(h.send("list", timeout=25))
    # Finish a pager if the session has not already advanced it.
    tail = h.plain(h.console_tail())
    if "return to continue" in tail.lower() and ">> ''" not in tail[-400:]:
        pass
    print(text[-1800:])
    return tail


if __name__ == "__main__":
    path = sys.argv[1:]
    if path == ["list"]:
        shop_list()
    else:
        walk(path)
    print("DONE")
