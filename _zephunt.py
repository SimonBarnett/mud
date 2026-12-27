"""Hunt west on Esoteric Street to the Zephire shop and sell."""
import _circhunt
import _wayhunt as w


def shop_dir(note: str, found: list[str]) -> str:
    low = note.lower()
    if "second hand" not in low and "second-hand" not in low and "general store" not in low:
        return ""
    for direction in ("south", "west", "north", "east"):
        if direction in found and direction in low:
            return direction
    return ""


def main() -> None:
    w.h.send("look")
    steps = w.load()
    last = "north"
    for _ in range(35):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        door = shop_dir(note, found)
        if door:
            chunk = w.h.send(door)
            if w.blocked(chunk):
                print(f"FAULT blocked {door}")
                return
            steps.append((door, w.room_note()))
            w.save(steps)
            print(f"{len(steps)} {door} shop", flush=True)
            _circhunt.sell_loot()
            print("SOLD", flush=True)
            back = w.h.BACK.get(door, "")
            if back in w.h.exits_of(w.room()):
                w.h.send(back)
                steps.append((back, w.room_note()))
                w.save(steps)
            print("HIT zephire store")
            return
        back = w.h.BACK.get(last, "")
        choice = ""
        low = note.lower()
        for direction in ("west", "southwest", "north", "northwest"):
            if direction in found and direction != back and direction in low:
                choice = direction
                break
        if not choice:
            for direction in ("west", "southwest", "north"):
                if direction in found and direction != back:
                    choice = direction
                    break
        if not choice:
            print(f"FAULT no forward exit {found}")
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
    print("FAULT zephire store not reached")


if __name__ == "__main__":
    main()
