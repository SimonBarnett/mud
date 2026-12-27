"""South off Minger Way, east along Filigree, south into the quaint store, sell."""
import _circhunt
import hunt_loop as h


def here() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def look() -> str:
    room = here()
    if "obvious exit" not in room.lower():
        h.send("look")
        room = here()
    return room


def main() -> None:
    last = ""
    for _ in range(8):
        room = look()
        low = " ".join(room.lower().split())
        found = h.exits_of(room)
        if "quaint store" in low and "counter" in low and found == ["north"]:
            _circhunt.sell_loot()
            print("SOLD")
            return
        if "sigils" in low or "krazzander" in low or "magic wands" in low:
            step = "north" if "north" in found else ""
        elif "minger" in low and "south" in found and "filigree" in low:
            step = "south"
        elif "south" in found and ("quaint store" in low or "general store" in low):
            step = "south"
        elif "filigree" in low and "east" in found and last != "west":
            step = "east"
        elif "outside the mended drum" in low and "east" in found:
            step = "east"
        else:
            print(f"FAULT {found} :: {low[:220]}")
            return
        if step not in found:
            print(f"FAULT {step} not in {found}")
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?", "no exit")):
            print(f"HALT {step}")
            return
        last = step
        print(step, flush=True)
    print("FAULT not in the store")


if __name__ == "__main__":
    main()
