import hunt_loop as h

BACK = h.BACK
BAD = ("you can't go", "you cannot go", "what?", "there is no exit", "alas, you cannot", "that doesn't work")


def room() -> str:
    return h.plain(h.fresh_text(h.console()))


def go(step: str) -> bool:
    found = h.exits_of(room())
    if step not in found:
        print(f"STOP missing {step} exits={found}", flush=True)
        print(room()[:900], flush=True)
        return False
    chunk = h.plain(h.send(step, timeout=25))
    if any(bad in chunk.lower() for bad in BAD):
        print("STOP blocked", step, flush=True)
        return False
    print("STEP", step, flush=True)
    return True


came = "west"
for _ in range(20):
    text = room()
    low = text.lower()
    found = h.exits_of(text)
    if "official potion shop" in low:
        print("HERE SHOP", flush=True)
        print(text[:700], flush=True)
        break
    forward = [d for d in found if d != came]
    if "shop to the north" in low or "mounted" in low:
        forward = [d for d in forward if d != "north"]
    if "blood alley" in low:
        forward = [d for d in forward if d != "southwest"]
    # Stay on God while the room says it goes east and that exit is open.
    if "god street goes east" in low and "east" in forward and came == "west":
        step = "east"
    elif len(forward) == 1:
        step = forward[0]
    else:
        print(f"JUNCTION exits={found} came={came}", flush=True)
        print(text[:900], flush=True)
        break
    if not go(step):
        break
    came = BACK.get(step, "")
print("DONE", flush=True)
