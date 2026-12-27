import hunt_loop as h

ROUTE = (
    ["south", "up", "southeast", "east", "northeast"]
    + ["north"] * 4
    + ["west", "north", "west", "south", "west", "south", "southwest", "southwest", "south"]
    + ["northwest"] * 4
    + ["west", "west", "west", "southwest", "southwest", "west", "southwest", "west", "west", "south"]
)


def current() -> str:
    text = h.plain(h.send("look", timeout=20))
    print(text)
    return text


here = current()
for step in ROUTE:
    low = " ".join(here.lower().split())
    if "quaint store" in low and "filigree" in low:
        print("DONE")
        raise SystemExit(0)
    exits = h.exits_of(here)
    print("EXITS", exits, "WANT", step)
    if step not in exits and not (step == "down"):
        print("FAULT", step, "not in", exits)
        raise SystemExit(2)
    moved = h.plain(h.send(step, timeout=20))
    print(moved)
    here = moved if "obvious exit" in moved.lower() else current()

low = " ".join(here.lower().split())
if "quaint store" in low and "filigree" in low:
    print("DONE")
else:
    print("FAULT not in quaint store")
    raise SystemExit(2)
