import hunt_loop as h

BACK = h.BACK
BAD = ("you can't go", "you cannot go", "what?", "there is no exit", "alas, you cannot", "that doesn't work")


def room() -> str:
    return h.plain(h.fresh_text(h.console()))


def go(step: str) -> bool:
    found = h.exits_of(room())
    if step not in found:
        print(f"STOP missing {step} exits={found}", flush=True)
        print(room()[:800], flush=True)
        return False
    chunk = h.plain(h.send(step, timeout=25))
    low = chunk.lower()
    if any(bad in low for bad in BAD):
        print("STOP blocked", step, flush=True)
        return False
    print("STEP", step, flush=True)
    return True


came = "southeast"
if not go("northwest"):
    raise SystemExit(0)

for _ in range(18):
    text = room()
    low = text.lower()
    if "official potion shop" in low or "welcome soap" in low and "west" in h.exits_of(text):
        print("LOOK", flush=True)
        print(text[:900], flush=True)
        if "official potion shop" in low:
            break
    found = h.exits_of(text)
    forward = [d for d in found if d != came]
    if "blood alley" in low:
        forward = [d for d in forward if d != "southwest"]
    if len(forward) != 1:
        print(f"JUNCTION exits={found} came={came}", flush=True)
        print(text[:900], flush=True)
        break
    if not go(forward[0]):
        break
    came = BACK.get(forward[0], "")
print("DONE", flush=True)
