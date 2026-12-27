"""Leave the Lobbin shop and hunt toward the Zephire second-hand shop."""
import _circhunt
import _wayhunt as w

ORDER = (
    "northwest",
    "west",
    "north",
    "northeast",
    "southeast",
    "south",
    "southwest",
    "east",
)


def interior(low: str) -> bool:
    return "second hand" in low or "second-hand" in low or "general store" in low


def shop_door(low: str, direction: str) -> bool:
    if interior(low):
        return False
    mark = f"to the {direction}"
    if mark not in low:
        return False
    return any(word in low for word in ("shop", "house", "door", "stall"))


def main() -> None:
    steps = w.load()
    last = "north"
    for _ in range(28):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        low = note.lower()
        door = ""
        if interior(low):
            for direction in ("south", "north", "west", "east"):
                if direction in found and direction in low:
                    door = direction
                    break
        if door:
            chunk = w.h.send(door)
            if w.blocked(chunk):
                print(f"FAULT blocked {door}")
                return
            _circhunt.sell_loot()
            print("SOLD", flush=True)
            back = w.h.BACK.get(door, "")
            if back in w.h.exits_of(w.room()):
                w.h.send(back)
            print("HIT zephire store")
            return
        back = w.h.BACK.get(last, "")
        if len(found) == 1:
            choice = found[0]
        else:
            choice = ""
            named = ""
            if "zephire" in low:
                for direction in ORDER:
                    if direction in found and f"to the {direction}" in low:
                        named = direction
                        break
            if named and named != back:
                choice = named
            else:
                for direction in ORDER:
                    if direction not in found or direction == back:
                        continue
                    if shop_door(low, direction):
                        continue
                    choice = direction
                    break
        if not choice:
            print(f"FAULT no zephire exit {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = w.room_note()
        steps.append((choice, got))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "zephire" in got.lower():
            print("ON zephire", flush=True)
    print("FAULT zephire store not reached")


if __name__ == "__main__":
    main()
