"""Lead the mime into Pseudopolis Yard, waiting for him after each step."""
import time
import hunt_loop as h


def latest():
    return h.plain(h.latest_room(h.console()))


def wait_mime(mark: int, seconds: float = 8) -> bool:
    deadline = time.time() + seconds
    while time.time() < deadline:
        tail = h.plain(h.console())[mark:].lower()
        if "mime artist arrives" in tail or "pursues you" in tail:
            # Confirm he did not then leave.
            lost = tail.rfind("stops following you")
            back = max(tail.rfind("pursues you"), tail.rfind("mime artist arrives"))
            if lost > back:
                return False
            return True
        if "stops following you" in tail:
            return False
        time.sleep(0.3)
    return False


def step(direction: str) -> None:
    room = latest()
    exits = h.exits_of(room)
    if direction not in exits:
        print("HALT missing", direction, exits, flush=True)
        print(room[-500:], flush=True)
        raise SystemExit(2)
    mark = len(h.console())
    try:
        h.send(direction, timeout=20)
    except SystemExit:
        print("HALT blocked", direction, flush=True)
        raise
    room = latest()
    print("STEP", direction, "EXITS", " ".join(h.exits_of(room)), flush=True)
    print(room.split("obvious exit")[0][-260:].replace("\n", " "), flush=True)
    if not wait_mime(mark):
        print("HALT mime did not follow", direction, flush=True)
        print(h.plain(h.console())[-500:], flush=True)
        raise SystemExit(3)
    print("FOLLOWED", direction, flush=True)


print("START", " ".join(h.exits_of(latest())), flush=True)
step("northwest")
# Into the Yard toward the Opera House.
for i in range(6):
    room = latest()
    low = room.lower()
    exits = h.exits_of(room)
    print("HERE", " ".join(exits), flush=True)
    if "stage door" in low or "back entrance" in low or "opera house" in low and "north side" in low:
        print("OPERA", flush=True)
        break
    if "north" in exits and ("pseudopolis" in low or "opera" in low or "yard" in low):
        step("north")
        continue
    print("HALT no yard step", exits, flush=True)
    print(room[-700:], flush=True)
    raise SystemExit(2)

print("DONE", flush=True)
print(latest()[-900:], flush=True)
print(h.plain(h.console())[-400:], flush=True)
