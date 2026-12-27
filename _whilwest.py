"""West through Whilom onto Zephire, then north into the second-hand shop."""
import _circhunt
import _wayhunt as w


def here() -> str:
    text = w.h.plain(w.h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def shop(low: str) -> bool:
    return any(word in low for word in ("second hand", "second-hand", "general store", "mrs green", "pohs dnah", "dnoces"))


def main() -> None:
    steps = w.load()
    last = "southeast"
    for _ in range(10):
        room = here()
        low = room.lower()
        if "obvious exit" not in low:
            w.h.send("look")
            room = here()
            low = room.lower()
        state = w.hunt_here()
        room = here()
        if "obvious exit" not in room.lower():
            w.h.send("look")
            room = here()
        found = w.h.exits_of(room)
        low = room.lower()
        if shop(low) and "south" in found:
            w.h.send("south")
            _circhunt.sell_loot()
            print("SOLD", flush=True)
            print("HIT zephire store")
            return
        if low.startswith("whilom") or "whilom alley is" in low:
            order = ("west", "northwest")
        elif "zephire" in low and "whilom" in low and "southeast" in found:
            order = ("north", "northwest")
        elif "zephire" in low:
            order = ("north", "northwest", "northeast", "west")
        else:
            order = ("west", "north", "northwest")
        back = w.h.BACK.get(last, "")
        choice = next((d for d in order if d in found and d != back), "")
        if not choice:
            print(f"FAULT no street {found}")
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        got = here()
        steps.append((choice, " ".join(got.split())[:180]))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
    print("FAULT zephire store not reached")


if __name__ == "__main__":
    main()
