"""Relight the ring, leave the Apex Club, and hunt back toward Zephire."""
import _circhunt
import _wayhunt as w

LEAVE = ("west", "north", "out")
STREET = (
    "north",
    "northeast",
    "northwest",
    "west",
    "southwest",
    "southeast",
    "east",
    "south",
)


def inside(low: str) -> bool:
    return any(
        word in low
        for word in ("apex club", "it's dark", "courtyard", "iron gate", "bodyguard")
    )


def interior_shop(low: str) -> bool:
    return "second hand" in low or "second-hand" in low or "general store" in low


def main() -> None:
    chunk = w.h.send("flick ring", timeout=20)
    print(chunk[-240:].replace("\n", " "), flush=True)
    steps = w.load()
    last = "south"
    for _ in range(20):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        note = w.room_note()
        low = note.lower()
        found = w.h.exits_of(w.room())
        if inside(low) or "dark here" in w.room().lower():
            choice = ""
            for direction in LEAVE:
                if direction in found:
                    choice = direction
                    break
            if not choice:
                print(f"FAULT stuck inside {found}")
                return
            chunk = w.h.send(choice)
            print(f"leave {choice}", flush=True)
            if w.blocked(chunk) or "step foot" in chunk.lower():
                print(f"FAULT blocked {choice}")
                return
            continue
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        low = note.lower()
        if interior_shop(low):
            door = ""
            for direction in ("south", "north", "west", "east"):
                if direction in found and direction in low:
                    door = direction
                    break
            if door:
                w.h.send(door)
                _circhunt.sell_loot()
                print("SOLD", flush=True)
                print("HIT zephire store")
                return
        back = w.h.BACK.get(last, "")
        choice = ""
        if "zephire" in low:
            for direction in STREET:
                if direction in found and direction != back and f" {direction}" in f" {low}":
                    choice = direction
                    break
        if not choice:
            for direction in ("north", "northeast", "northwest", "west"):
                if direction in found and direction != back:
                    if f"to the {direction}" in low and any(
                        word in low for word in ("building", "gate", "plaque", "club", "shop")
                    ):
                        continue
                    choice = direction
                    break
        if not choice:
            print(f"FAULT no street {found} {note[:120]}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk) or "step foot" in chunk.lower() or "not allowed" in chunk.lower():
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
