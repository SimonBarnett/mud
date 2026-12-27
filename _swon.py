"""Hunt southwest from Washer Way until Euphrasy or Esoteric Street."""
import _wayhunt as w


def main() -> None:
    w.h.send("look")
    steps = w.load()
    last = "west"
    for _ in range(25):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        note = w.room_note().lower()
        if "euphrasy" in note or "esoteric" in note:
            print("HIT esoteric street")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        back = w.h.BACK.get(last, "")
        note = w.room_note().lower()
        choice = ""
        for direction in ("southwest", "south", "west"):
            if direction not in found or direction == back:
                continue
            if direction == "south" and "house" in note:
                continue
            choice = direction
            break
        if not choice:
            print(f"FAULT no forward exit {found}")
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
        if "euphrasy" in got.lower() or "esoteric" in got.lower():
            print("HIT esoteric street")
            return
    print("FAULT esoteric not reached")


if __name__ == "__main__":
    main()
