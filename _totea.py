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
        print(chunk[-600:], flush=True)
        return False
    print(f"STEP {step}", flush=True)
    return True


h.send("look", timeout=20)
print(room()[:500], flush=True)
if not go("west"):
    raise SystemExit(0)

came = "east"
for _ in range(35):
    text = room()
    low = text.lower()
    if "official potion shop" in low or "hexual healing" in low:
        print("HERE SHOP", flush=True)
        print(text[:600], flush=True)
        break
    found = h.exits_of(text)
    forward = [d for d in found if d != came]
    if "blood alley" in low:
        forward = [d for d in forward if d != "southwest"]
    # Attic Bee at Kicklebury: northwest stays on Attic Bee. South is Kicklebury.
    if "kicklebury" in low and "attic bee" in low and "northwest" in forward and came == "east":
        step = "northwest"
    elif len(forward) == 1:
        step = forward[0]
    else:
        print(f"JUNCTION exits={found} came={came}", flush=True)
        print(text[:800], flush=True)
        break
    if not go(step):
        break
    came = BACK.get(step, "")
else:
    print("STOP long", flush=True)
    print(room()[:800], flush=True)
print("DONE", flush=True)
