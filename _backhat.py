"""Walk from the plaza southwest edge back to Robert Hatchett."""
import hunt_loop as h

route = (
    "north",
    "west",
    "south",
    "west",
    "south",
    "southwest",
    "southwest",
    "south",
    "southeast",
    "south",
    "southwest",
    "southwest",
    "northwest",
    "southwest",
)
for direction in route:
    text = h.plain(h.send(direction, timeout=25))
    low = text.lower()
    print(direction, "ok" if "obvious exit" in low or "robert hatchett" in low else "CHECK")
    if "what?" in low or "can't go" in low or "cannot go" in low:
        print(text[-300:])
        raise SystemExit(2)
print(h.plain(h.send("look", timeout=20))[-280:])
print("DONE back")
