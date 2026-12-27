import hunt_loop as h

BAD = ("you can't go", "you cannot go", "what?", "there is no exit", "alas, you cannot", "that doesn't work")
STEPS = ["southeast", "southeast", "east", "east", "southeast", "south", "southwest", "west", "southwest"]


def room() -> str:
    return h.plain(h.fresh_text(h.console()))


for step in STEPS:
    found = h.exits_of(room())
    if step not in found:
        print(f"STOP missing {step} exits={found}", flush=True)
        print(room()[:700], flush=True)
        raise SystemExit(0)
    chunk = h.plain(h.send(step, timeout=25))
    if any(bad in chunk.lower() for bad in BAD):
        print("STOP blocked", step, flush=True)
        print(chunk[-400:], flush=True)
        raise SystemExit(0)
    print("STEP", step, flush=True)
print(room()[:700], flush=True)
print("DONE", flush=True)
