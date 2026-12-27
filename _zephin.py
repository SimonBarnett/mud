"""Back up Upper Broadway to the Esoteric corner, then southeast onto Zephire."""
import _circhunt
import _wayhunt as w

BACK = ("northwest", "north", "northeast", "northeast")


def shop(low: str) -> bool:
    return any(word in low for word in ("second hand", "second-hand", "general store", "mrs green", "pohs dnah"))


def main() -> None:
    steps = w.load()
    for direction in BACK:
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        found = w.h.exits_of(w.room())
        if direction not in found:
            print(f"FAULT missing {direction} {found}")
            return
        w.hunt_here()
        chunk = w.h.send(direction)
        if w.blocked(chunk):
            print(f"FAULT blocked {direction}")
            return
        got = w.room_note()
        steps.append((direction, got))
        w.save(steps)
        print(f"{len(steps)} {direction}", flush=True)
        if "zephire" in got.lower() and "southeast" in w.h.exits_of(w.room()):
            break
    last = "northeast"
    for _ in range(12):
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        low = note.lower()
        if shop(low):
            door = next((d for d in ("south", "north", "east", "west") if d in found and d in low), "south" if "south" in found else "")
            if door:
                w.h.send(door)
                _circhunt.sell_loot()
                print("SOLD", flush=True)
                print("HIT zephire store")
                return
        if "zephire" not in low and "southeast" != last:
            print(f"ON {note[:140]}")
        choice = ""
        if "southeast" in found and ("zephire" in low or last == "southeast"):
            choice = "southeast"
        elif "south" in found and "zephire" in low:
            choice = "south"
        if not choice:
            print(f"FAULT lost zephire {found} {note[:140]}")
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
