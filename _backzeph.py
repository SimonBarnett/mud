"""North out of the Apex gate and back up Esoteric toward Zephire."""
import _circhunt
import _wayhunt as w

ORDER = ("north", "northeast", "northwest", "west", "southeast", "east", "southwest")


def shop(low: str) -> bool:
    return "second hand" in low or "second-hand" in low or "general store" in low


def bad_door(low: str, direction: str) -> bool:
    if f"to the {direction}" not in low:
        return False
    return any(word in low for word in ("building", "gate", "plaque", "club", "shop", "house"))


def main() -> None:
    steps = w.load()
    last = "south"
    for _ in range(22):
        body = w.room().lower()
        if "obvious exit" not in body:
            print("FAULT no room")
            return
        note = w.room_note()
        low = note.lower()
        found = w.h.exits_of(w.room())
        if "gravel path" in body or "courtyard to the south" in body:
            chunk = w.h.send("north")
            print("north out", flush=True)
            if w.blocked(chunk):
                print("FAULT blocked north")
                return
            last = "north"
            continue
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        low = note.lower()
        if shop(low):
            door = next((d for d in ("south", "north", "east", "west") if d in found and d in low), "")
            if door:
                w.h.send(door)
                _circhunt.sell_loot()
                print("SOLD", flush=True)
                print("HIT zephire store")
                return
        back = w.h.BACK.get(last, "")
        choice = ""
        if "zephire" in low:
            for direction in ORDER:
                if direction in found and direction != back and direction in low:
                    choice = direction
                    break
        if not choice:
            for direction in ORDER:
                if direction not in found or direction == back or bad_door(low, direction):
                    continue
                choice = direction
                break
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk) or "not allowed" in chunk.lower() or "step foot" in chunk.lower():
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
