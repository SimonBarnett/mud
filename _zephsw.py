"""Southwest and west on Esoteric toward the Zephire turn. Skip Vagabond and clubs."""
import _circhunt
import _wayhunt as w

ORDER = ("southwest", "west", "south", "southeast", "northwest", "north", "northeast", "east")


def shop(low: str) -> bool:
    return "second hand" in low or "second-hand" in low or "general store" in low


def skip_dir(low: str, direction: str) -> bool:
    if direction == "northwest" and "plaque" in low:
        return True
    bit = f"to the {direction}"
    if bit not in low and f"{direction}" not in low:
        return False
    if "vagabond" in low and direction == "southeast":
        return True
    if "lobbin" in low and direction == "south":
        return True
    if any(word in low for word in ("club", "building", "gate")) and bit in low:
        return True
    return False


def main() -> None:
    steps = w.load()
    last = "northeast"
    # last northeast would make southwest the reverse. Force the reverse to be northeast.
    last = "southwest"
    last = "northeast"
    # BACK[northeast] is southwest, which is the way we want, so do not treat it as back.
    back_block = "northeast"
    for _ in range(18):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note()
        low = note.lower()
        if shop(low) or "pohs dnah" in low:
            door = next((d for d in ("south", "north", "east", "west") if d in found and d in low), "")
            if not door and "south" in found:
                door = "south"
            if door:
                w.h.send(door)
                _circhunt.sell_loot()
                print("SOLD", flush=True)
                print("HIT zephire store")
                return
        choice = ""
        if "southeast" in found and "northwest" in found and "plaque" in low:
            choice = "southeast"
        elif "zephire" in low:
            for direction in ORDER:
                if direction in found and direction in low:
                    choice = direction
                    break
        if not choice:
            for direction in ORDER:
                if direction not in found or direction == back_block:
                    continue
                if skip_dir(low, direction):
                    continue
                choice = direction
                break
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk) or "not allowed" in chunk.lower():
            print(f"skip {choice}", flush=True)
            back_block = choice
            continue
        got = w.room_note()
        steps.append((choice, got))
        w.save(steps)
        back_block = w.h.BACK.get(choice, "")
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "zephire" in got.lower():
            print("ON zephire", flush=True)
    print("FAULT zephire store not reached")


if __name__ == "__main__":
    main()
