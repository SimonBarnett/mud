import hunt_loop as h

BACK = h.BACK
BAD = ("you can't go", "you cannot go", "what?", "there is no exit", "alas, you cannot", "that doesn't work")
# Back from Treacle Mine approach to the Cheap / Quirm / God corner, then onto God Street.
STEPS = ["southeast", "southeast", "east", "east", "southeast", "southeast"]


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
        print(chunk[-400:], flush=True)
        return False
    print("STEP", step, flush=True)
    return True


came = ""
for step in STEPS:
    if not go(step):
        raise SystemExit(0)
    came = BACK.get(step, "")

for _ in range(28):
    text = room()
    low = text.lower()
    found = h.exits_of(text)
    if "official potion shop" in low or "witches' guild official" in low:
        print("HERE SHOP", flush=True)
        print(text[:700], flush=True)
        break
    forward = [d for d in found if d != came]
    if "blood alley" in low:
        forward = [d for d in forward if d != "southwest"]
    if "house to the south" in low or "shabby" in low and "house" in low:
        forward = [d for d in forward if d != "south"]
    if len(forward) != 1:
        print(f"JUNCTION exits={found} came={came}", flush=True)
        print(text[:900], flush=True)
        break
    if not go(forward[0]):
        break
    came = BACK.get(forward[0], "")
else:
    print("STOP long", flush=True)
    print(room()[:700], flush=True)
print("DONE", flush=True)
