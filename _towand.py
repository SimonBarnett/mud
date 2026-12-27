import hunt_loop as h

# Bank -> Hatchett, then the verified vault route. No Widdershins.
ROUTE = (
    "southwest",
    "northwest",
    "northwest",
    "southwest",
    "northeast",
    "southeast",
    "northeast",
    "northeast",
    "north",
    "northeast",
    "down",
    "north",
)


def room() -> str:
    text = h.plain(h.send("look", timeout=20))
    print(text)
    return text


here = room()
for step in ROUTE:
    exits = h.exits_of(here)
    print("EXITS", exits, "WANT", step)
    if step not in exits:
        print("FAULT", step, "not in", exits)
        raise SystemExit(2)
    moved = h.plain(h.send(step, timeout=20))
    print(moved)
    here = moved if "obvious exit" in moved.lower() else room()
    low = " ".join(here.lower().split())
    if "northwestern extreme of upper broadway" in low and step == "southwest":
        print("FAULT widdershins")
        raise SystemExit(2)

here = room()
if "iron-lined" not in here.lower():
    print("FAULT not in vault")
    raise SystemExit(2)
print("DONE")
