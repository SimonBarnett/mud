"""From the Esoteric club corner, southeast onto Zephire and into the shop."""
import _circhunt
import _wayhunt as w

ORDER = (
    "southeast",
    "south",
    "northeast",
    "east",
    "west",
    "southwest",
    "north",
)
SKIP = {"northwest"}


def interior(low: str) -> bool:
    return "second hand" in low or "second-hand" in low or "general store" in low


def shop_door(low: str, direction: str) -> bool:
    if interior(low):
        return False
    if f"to the {direction}" not in low:
        return False
    return any(word in low for word in ("shop", "house", "door", "stall", "club"))


def main() -> None:
    steps = w.load()
    last = "south"
    for _ in range(24):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        low = note.lower()
        door = ""
        if interior(low) or "pohs dnah" in low or "dnoces" in low:
            for direction in ("south", "north", "west", "east"):
                if direction in found and direction in low:
                    door = direction
                    break
            if not door and "south" in found and ("pohs" in low or "second" in low):
                door = "south"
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
        choice = ""
        if "zephire" in low:
            for direction in ORDER:
                if direction in found and direction not in SKIP and f" {direction}" in low:
                    if direction != back:
                        choice = direction
                        break
        if not choice:
            for direction in ORDER:
                if direction not in found or direction in SKIP or direction == back:
                    continue
                if shop_door(low, direction):
                    continue
                choice = direction
                break
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"skip bounce {choice}", flush=True)
            SKIP.add(choice)
            continue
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
