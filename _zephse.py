"""Southeast onto Zephire from the Esoteric corner, then into the second-hand shop."""
import _circhunt
import _wayhunt as w


def shop(low: str) -> bool:
    return any(word in low for word in ("second hand", "second-hand", "general store", "mrs green", "pohs dnah"))


def main() -> None:
    steps = w.load()
    last = "northeast"
    for _ in range(14):
        body = w.room()
        low = body.lower()
        if "obvious exit" not in low:
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(body)
        if shop(low):
            door = next((d for d in ("south", "north", "east", "west") if d in found and d in low), "")
            if door:
                w.h.send(door)
                _circhunt.sell_loot()
                print("SOLD", flush=True)
                print("HIT zephire store")
                return
        choice = ""
        if "zephire" in low and "southeast" in found and last != "southeast":
            choice = "southeast"
        elif last == "southeast" and "southeast" in found:
            choice = "southeast"
        elif "zephire" in low:
            for direction in ("south", "east", "southeast", "southwest", "north", "west"):
                if direction in found and direction in low and direction != w.h.BACK.get(last, ""):
                    choice = direction
                    break
        if not choice:
            print(f"FAULT lost zephire {found}")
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
