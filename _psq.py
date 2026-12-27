"""Cross Parsnip Place toward Tenth Egg. Do not return to the Hippo or the Onion Gate."""
import _wayhunt as w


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
    if "tenth egg" in low and "various" not in low:
        for direction in ("east", "northeast", "north", "west"):
            if direction in found and f"tenth egg" in low and direction != back:
                if direction in low:
                    return direction
    if "onion gate" in low and "southwest" in found:
        found = [d for d in found if d != "southwest"]
    if "hippo" in low and "northeast" in found:
        found = [d for d in found if d != "northeast"]
    for direction in ("south", "west", "east"):
        if direction in found and direction != back:
            return direction
    return ""


def main() -> None:
    steps = w.load()
    last = ""
    for _ in range(8):
        room = look()
        low = room.lower()
        if "tenth egg street" in low and "various" not in low:
            print("HIT tenth egg")
            return
        if "mincing street" in low or "hartley" in low:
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
        glow = got.lower()
        if "tenth egg street" in glow and "various" not in glow:
            print("HIT tenth egg")
            return
    print("FAULT tenth egg not reached")


if __name__ == "__main__":
    main()
