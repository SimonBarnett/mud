"""From the headquarters entrance to the guild smithy, then fix weapons."""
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
    room = look()
    low = room.lower()
    if "double door" in low or "closed" in low:
        h.send("open southwest door")
        print("opened", flush=True)
    for step in ("southwest", "southwest", "northwest"):
        room = look()
        found = h.exits_of(room)
        flat = " ".join(room.split())
        print(f"AT {flat[:180]}", flush=True)
        print(f"EXITS {found}", flush=True)
        if step not in found:
            print(f"FAULT {step}")
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?", "there is no exit")):
            print(f"HALT {step}")
            return
        print(f"{step} ok", flush=True)
    room = look()
    print("HERE", " ".join(room.split())[:500], flush=True)


if __name__ == "__main__":
    main()
