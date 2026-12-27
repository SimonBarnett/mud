"""Leave The Hippo southwest and take Losing Street toward Parsnip Place."""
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
    if "the hippo" in low and "losing street" not in low:
        for direction in ("southwest", "west"):
            if direction in found and direction != back:
                return direction
    if "parsnip place" in low and "southwest" in found and back != "southwest":
        return "southwest"
    if "losing street" in low and "the hippo" in low:
        if "west" in found and back != "west":
            return "west"
        if "southwest" in found and back != "southwest":
            return "southwest"
    if "losing street" in low:
        for direction in ("southwest", "west"):
            if direction in found and direction != back:
                return direction
    return ""


def main() -> None:
    steps = w.load()
    last = ""
    for _ in range(8):
        room = look()
        low = room.lower()
        if "parsnip place" in low and "lies" not in low and "distance" not in low:
            print("HIT parsnip")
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
        if "parsnip place" in got.lower() and "lies" not in got.lower() and "distance" not in got.lower():
            print("HIT parsnip")
            return
    print("FAULT parsnip not reached")


if __name__ == "__main__":
    main()
