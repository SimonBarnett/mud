"""Hunt west along Washer Way to the Euphrasy turn, then along Euphrasy to Esoteric."""
import _wayhunt as w


def go(steps, choice, state):
    chunk = w.h.send(choice)
    if w.blocked(chunk):
        print(f"FAULT blocked {choice}")
        w.save(steps)
        return None
    note = w.room_note()
    steps.append((choice, note))
    w.save(steps)
    print(f"{len(steps)} {choice} {state}", flush=True)
    return note


def main() -> None:
    w.h.send("look")
    steps = w.load()
    phase = "back"
    last = "east"
    for _ in range(30):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        if "embark" in w.room().lower() and "ferry" in w.room().lower():
            pass
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        note = w.room_note().lower()
        back = w.h.BACK.get(last, "")
        if phase == "back":
            if "euphrasy" in note and "south" in found:
                choice = "south"
                phase = "on"
            elif "west" in found:
                choice = "west"
            else:
                print(f"FAULT no washer return {found}")
                return
        else:
            if "esoteric" in note:
                print("HIT esoteric street")
                return
            choice = ""
            for direction in ("south", "west", "southwest"):
                if direction in found and direction != back and direction in note:
                    choice = direction
                    break
            if not choice:
                for direction in ("south", "west", "southwest"):
                    if direction in found and direction != back:
                        choice = direction
                        break
            if not choice:
                print(f"FAULT no euphrasy exit {found}")
                return
        got = go(steps, choice, state)
        if got is None:
            return
        last = choice
        if phase == "on" and ("esoteric" in got.lower() or "euphrasy" in got.lower() and choice == "south"):
            if "esoteric" in got.lower():
                print("HIT esoteric street")
                return
            if "euphrasy" in got.lower():
                print("HIT euphrasy street", flush=True)
    print("FAULT esoteric not reached")


if __name__ == "__main__":
    main()
