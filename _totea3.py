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
        print(f"STOP blocked {step}", flush=True)
        print(chunk[-400:], flush=True)
        return False
    print(f"STEP {step}", flush=True)
    return True


came = "south"
if not go("north"):
    raise SystemExit(0)

for _ in range(20):
    text = room()
    low = text.lower()
    if "official potion shop" in low or "hexual healing" in low:
        print("HERE SHOP", flush=True)
        print(text[:700], flush=True)
        break
    found = h.exits_of(text)
    forward = [d for d in found if d != came]
    if "blood alley" in low:
        forward = [d for d in forward if d != "southwest"]
    # Do not step into Cosmopilite or another shop door when the street also continues.
    if len(forward) == 1:
        step = forward[0]
    else:
        print(f"JUNCTION exits={found} came={came}", flush=True)
        print(text[:900], flush=True)
        break
    if not go(step):
        break
    came = BACK.get(step, "")
print("DONE", flush=True)
