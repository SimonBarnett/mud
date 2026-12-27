"""Hunt north from Endless onto Lobbin Clout toward the Zephire shop."""
import _circhunt
import _wayhunt as w


def main() -> None:
    steps = w.load()
    last = "southwest"
    for _ in range(22):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        low = note.lower()
        door = ""
        if "second hand" in low or "second-hand" in low or "general store" in low:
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
        choice = ""
        for direction in ("north", "northwest", "west", "northeast"):
            if direction in found and direction != back:
                choice = direction
                break
        if not choice:
            print(f"FAULT no dolly exit {found}")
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
