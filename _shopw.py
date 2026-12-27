"""Step west into the Upper Broadway shop and sell if it buys loot."""
import _circhunt
import _wayhunt as w


def main() -> None:
    chunk = w.h.send("west")
    if w.blocked(chunk) or "step foot" in chunk.lower():
        print("FAULT blocked west")
        return
    note = w.room_note()
    print(note[:240], flush=True)
    low = note.lower()
    if "second hand" in low or "second-hand" in low or "general store" in low or "mrs green" in low:
        _circhunt.sell_loot()
        print("SOLD", flush=True)
        print("HIT zephire store")
        return
    if "east" in w.h.exits_of(w.room()):
        w.h.send("east")
    print("NOT shop", flush=True)


if __name__ == "__main__":
    main()
