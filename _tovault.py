"""From the Barbican vault to Robert Hatchett. No fights."""
import hunt_loop as h


def own(text: str) -> str:
    low = h.plain(text).lower()
    at = low.find("in the distance")
    return low if at < 0 else low[:at]


def show(cmd: str, text: str, exits: list[str]) -> None:
    print(cmd, ",".join(exits))
    print(" ", " ".join(own(text).split())[:200])


def go(cmd: str) -> tuple[str, list[str]]:
    chunk = h.send(cmd, timeout=25)
    text = h.plain(chunk)
    exits = h.exits_of(chunk)
    show(cmd, text, exits)
    low = text.lower()
    if "what?" in low or "can't go" in low or "cannot go" in low:
        h.halt(f"blocked {cmd}")
    return text, exits


text, exits = go("look")
# Leave the vault if we are still inside it.
if "iron-lined" in text.lower() or ("vault" in own(text) and "south" in exits and "nella" not in own(text)):
    text, exits = go("south")
if "nella" in text.lower() or ("cellar" in text.lower() and "up" in exits):
    text, exits = go("up")

for _ in range(24):
    here = own(text)
    low = text.lower()
    if "headquarters" in here and "entrance" in here and "hatchett" in low:
        print("ARRIVED hatchett")
        break
    if "courtyard" in here and "headquarters" in here:
        if "northeast" in exits:
            text, exits = go("northeast")
            continue
        h.halt("courtyard")
    if "the gate to the patrician" in here:
        if "southwest" in exits:
            text, exits = go("southwest")
            continue
        h.halt("gate")
    if "northwestern extreme" in here:
        text, exits = go("northwest")
        continue
    if "secluded" in here or "oasis of calm" in here:
        if "southwest" in exits:
            text, exits = go("southwest")
            continue
        h.halt(f"secluded {exits}")
    if "jolson" in here:
        text, exits = go("west")
        continue
    # Toward the palace along Turnwise, then Upper Broadway.
    if "extends northwest towards the maul" in here and "south" in exits:
        text, exits = go("south")
        continue
    if "extends north and southwest" in here and "southwest" in exits:
        text, exits = go("southwest")
        continue
    if "upper broadway fork" in here and "southwest" in exits:
        text, exits = go("southwest")
        continue
    if "turnwise broadway" in here and "southwest" in exits and "maul" not in here:
        text, exits = go("southwest")
        continue
    if "turnwise broadway" in here and "south" in exits:
        text, exits = go("south")
        continue
    if "barbican arch" in here and "south" in exits:
        text, exits = go("south")
        continue
    h.halt(f"no rule {exits} :: {here[:140]}")
else:
    h.halt("too many")
print("DONE")
