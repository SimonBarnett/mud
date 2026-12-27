"""Hunt along Endless Street toward Hubwards Gate."""
import re

import _wayhunt as w


def main() -> None:
    w.h.send("look")
    steps = w.load()
    last = ""
    for _ in range(40):
        if "obvious exit" not in w.room().lower():
            print("FAULT no room")
            return
        note = w.room().lower()
        if "hubwards gate" in note or "you are at the hubwards" in note:
            print("HIT hubwards gate")
            return
        state = w.hunt_here()
        found = w.h.exits_of(w.room())
        back = w.h.BACK.get(last, "")
        if "ferry" in note and "south" in found:
            choice = "south"
        elif False:
            choice = ""
        if "embark" in found:
            found = [item for item in found if item != "embark"]
        if "ferry" not in note:
            choice = ""
        for direction in ("southwest", "southeast", "northeast", "northwest", "south", "north", "east", "west"):
            if direction in found and direction != back and re.search(rf"to the {direction}\b", note):
                choice = direction
                break
        if not choice:
            for direction in ("south", "southwest", "southeast"):
                if direction in found and direction != back:
                    choice = direction
                    break
        if not choice:
            print(f"FAULT no endless northeast {found}")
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
        if "hubwards gate" in got.lower():
            print("HIT hubwards gate")
            return
    print("FAULT hubwards gate not reached")


if __name__ == "__main__":
    main()
