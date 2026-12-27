"""Continue the hunt back to the quiet Small Gods keypad room."""
import re
import time
import hunt_loop as h

# Already walked: southeast south southwest south southeast, 4 southwest, 7 south, 1 east.
STEPS = (
    ["east"] * 3
    + ["south"] * 11
    + ["east"] * 4
    + ["northeast"]
    + ["east"] * 5
    + ["northeast", "east", "east"]
)


def latest():
    return h.plain(h.latest_room(h.console()))


def hp_low() -> bool:
    text = h.plain(h.console())[-5000:]
    found = re.findall(r"hp:\s*(\d+)\s*\((\d+)\)", text, re.I)
    if not found:
        return False
    cur, full = int(found[-1][0]), int(found[-1][1])
    return full > 0 and cur * 10 < full * 3


def light(room: str) -> str:
    low = room.lower()
    if "it's dark here, isn't it" in low or "its dark here, isn't it" in low:
        h.send("flick ring")
        h.send("look")
        return latest()
    return room


def arrived() -> bool:
    room = latest()
    low = room.lower()
    exits = h.exits_of(room)
    return (
        "quiet part of the street of small gods" in low
        and "templettes" in low
        and "northeast" in exits
        and "west" in exits
    )


def inside_drum(room: str) -> bool:
    low = room.lower()
    return "main bar of the mended drum" in low or (
        "mended drum" in low and "outside" not in low and "filigree" not in low and "short street" not in low
    )


def fight_here() -> str:
    room = light(latest())
    if hp_low():
        print("LOWHP skip fight", flush=True)
        return "low"
    return h.fight_room(room) or ""


print("START", " ".join(h.exits_of(latest())), flush=True)
fight_here()
bail_left = 0
for index, step in enumerate(STEPS, 1):
    room = light(latest())
    exits = h.exits_of(room)
    if step not in exits:
        print("HALT missing", step, exits, "at", index, flush=True)
        print(room[-500:], flush=True)
        raise SystemExit(2)
    try:
        h.send(step, timeout=25)
    except SystemExit:
        print("HALT blocked", step, "at", index, flush=True)
        raise
    time.sleep(0.2)
    room = light(latest())
    print("STEP", index, step, "EXITS", " ".join(h.exits_of(room)), flush=True)
    if inside_drum(room):
        print("HALT inside drum", flush=True)
        raise SystemExit(2)
    if arrived():
        if not hp_low():
            fight_here()
        print("BACK", flush=True)
        print(latest()[-500:], flush=True)
        raise SystemExit(0)
    if bail_left > 0:
        bail_left -= 1
        print("BAILSTEP", bail_left, flush=True)
        continue
    if hp_low():
        bail_left = 3
        print("LOWHP", flush=True)
        continue
    result = fight_here()
    if result in ("bail", "fled"):
        bail_left = 3
        print("BAIL", result, flush=True)

print("HALT route ended before the quiet Small Gods room", flush=True)
print(latest()[-500:], flush=True)
raise SystemExit(2)
