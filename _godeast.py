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
if not go("east"):
    raise SystemExit(0)

for _ in range(24):
    text = room()
    low = text.lower()
    found = h.exits_of(text)
    if "official potion shop" in low:
        print("HERE SHOP", flush=True)
        print(text[:700], flush=True)
        break
    forward = [d for d in found if d != came]
    if "blood alley" in low:
        forward = [d for d in forward if d != "southwest"]
    if "shop to the southwest" in low or "jaunty" in low:
        forward = [d for d in forward if d != "southwest"]
    if "welcome soap" in low or "heroes street" in low or "short street" in low:
        print(f"MARK exits={found} came={came}", flush=True)
        print(text[:900], flush=True)
        if len(forward) != 1:
            break
    if len(forward) != 1:
        print(f"JUNCTION exits={found} came={came}", flush=True)
        print(text[:900], flush=True)
        break
    step = forward[0]
    if not go(step):
        break
    came = BACK.get(step, "")
print("DONE", flush=True)
