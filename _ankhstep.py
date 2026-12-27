import hunt_loop as h

DIRS = ("northeast", "northwest", "southeast", "southwest", "north", "south", "east", "west")
REVERSE = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
    "northeast": "southwest",
    "southwest": "northeast",
    "northwest": "southeast",
    "southeast": "northwest",
}
came = "east"
steps = []
for _ in range(20):
    room = h.latest_room(h.console_tail())
    low = " ".join(room.lower().split())
    if "maudlin bridge" in low or "though fairly typical" in low:
        print("STOP intersection", steps)
        break
    exits = h.exits_of(room)
    if "chrononhotonthologos" in low and "south" in exits and "south" != REVERSE.get(came):
        prefer = ["south"]
    else:
        prefer = [d for d in ("northeast", "east", "southeast", "north") if d in exits and d != REVERSE.get(came)]
    if not prefer:
        prefer = [d for d in exits if d != REVERSE.get(came)]
    if not prefer:
        print("STOP no exit", exits, steps)
        break
    step = prefer[0]
    print("GO", step, "from", exits)
    h.send(step, timeout=20)
    steps.append(step)
    came = step
print("DONE", steps)
room = h.latest_room(h.console_tail())
print(" ".join(room.split())[-500:])
