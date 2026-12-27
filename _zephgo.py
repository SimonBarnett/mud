"""Follow Zephire past the chocolate shop and enter the second-hand shop."""
import _circhunt
import _wayhunt as w

DIRS = (
    "northeast",
    "northwest",
    "southeast",
    "southwest",
    "north",
    "south",
    "east",
    "west",
)


def shop(low: str) -> bool:
    return any(word in low for word in ("second hand", "second-hand", "general store", "mrs green", "pohs dnah", "dnoces"))


def main() -> None:
    steps = w.load()
    last = "east"
    for _ in range(16):
        body = w.room()
        low = body.lower()
        if "obvious exit" not in low:
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(body)
        low = w.room().lower()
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
        for direction in DIRS:
            if direction not in found or direction == back:
                continue
            if direction == "east" and ("chocolat" in low or "w&b" in low or "wienrich" in low):
                continue
            if direction in low:
                choice = direction
                break
        if not choice:
            for direction in DIRS:
                if direction in found and direction != back:
                    choice = direction
                    break
        if not choice:
            print(f"FAULT no street {found}")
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
