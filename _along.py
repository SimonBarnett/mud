"""Hunt the Endless exit that is not the way we just came."""
import _wayhunt as w

ORDER = ("south", "southwest", "southeast", "west", "north", "northeast", "northwest", "east")


def main() -> None:
    steps = w.load()
    last = "southwest"
    for _ in range(24):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        if "hubwards gate" in w.room().lower():
            print("HIT hubwards gate")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        back = w.h.BACK.get(last, "")
        choices = [d for d in ORDER if d in found and d != back]
        if not choices:
            print(f"FAULT no forward exit {found}")
            return
        choice = choices[0]
        chunk = w.h.send(choice)
        if w.blocked(chunk):
            print(f"FAULT blocked {choice}")
            return
        steps.append((choice, w.room_note()))
        w.save(steps)
        last = choice
        print(f"{len(steps)} {choice} {state}", flush=True)
    print("FAULT hubwards gate not reached")


if __name__ == "__main__":
    main()
