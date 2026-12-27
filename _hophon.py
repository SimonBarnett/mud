"""Hunt east and northeast along Hopper Street until Euphrasy or Esoteric Street."""
import _wayhunt as w

ROUTE_BACK = "west"


def main() -> None:
    w.h.send("look")
    steps = w.load()
    last = "east"
    for _ in range(40):
        note = w.room_note().lower()
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            w.save(steps)
            return
        if "euphrasy" in note or "esoteric" in note:
            print("HIT esoteric street")
            w.save(steps)
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        back = w.h.BACK.get(last, ROUTE_BACK)
        note = w.room_note().lower()
        choice = ""
        for direction in ("east", "northeast", "north"):
            if direction in found and direction != back and direction in note:
                choice = direction
                break
        if not choice:
            for direction in ("east", "northeast", "north"):
                if direction in found and direction != back:
                    choice = direction
                    break
        if not choice:
            print(f"FAULT no forward exit {found}")
            w.save(steps)
            return
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            w.save(steps)
            return
        note = w.room_note()
        steps.append((choice, note))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
        if "euphrasy" in note.lower() or "esoteric" in note.lower():
            print("HIT esoteric street")
            return
    print("FAULT hopper did not reach esoteric")
    w.save(steps)


if __name__ == "__main__":
    main()
