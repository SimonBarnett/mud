"""Southeast onto Tenth Egg Street and follow it. Do not return to Parsnip Place."""
import re
import _wayhunt as w

DIRS = (
    "northeast", "northwest", "southeast", "southwest",
    "north", "south", "east", "west",
)


def here() -> str:
    text = w.h.plain(w.h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def look() -> str:
    room = here()
    if "obvious exit" not in room.lower():
        w.h.send("look")
        room = here()
    return room


def choose(low: str, found: list[str], last: str) -> str:
    back = w.h.BACK.get(last, "")
    if "armoury" in low and "northeast" in found:
        found = [d for d in found if d != "northeast"]
    if "runs straight to the southeast" in low and "southeast" in found and back != "southeast":
        return "southeast"
    if "leads off southeast" in low and "southeast" in found:
        return "southeast"
    if "parsnip place" in low:
        found = [d for d in found if d not in ("north", "northwest", "west")]
    for direction in DIRS:
        if direction not in found or direction == back:
            continue
        if re.search(rf"to the {direction}\b", low) or re.search(rf"{direction}wards\b", low):
            return direction
    for direction in ("southeast", "east", "south"):
        if direction in found and direction != back:
            return direction
    return ""


def heal_first() -> None:
    w.h.send("sheathe cutlass")
    chunk = w.h.send("score", timeout=20)
    pair = w.h.hp_pair(chunk)
    if pair and pair[0] * 2 < pair[1]:
        w.h.send("sip waterskin")
        print(f"sip {pair[0]}/{pair[1]}", flush=True)
    w.h.club_ready()


def main() -> None:
    heal_first()
    steps = w.load()
    last = ""
    for _ in range(12):
        room = look()
        low = room.lower()
        if "hartley" in low or ("mincing street" in low and "cheap" in low):
            print("HIT mincing")
            return
        state = w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        choice = choose(low, found, last)
        if not choice or choice not in found:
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
        if "hartley" in got.lower() or ("mincing street" in got.lower() and "cheap" in got.lower()):
            print("HIT mincing")
            return
    print("FAULT mincing not reached")


if __name__ == "__main__":
    main()
