"""Hunt to Robert Hatchett. Fresh look only. Never reuse an old exit line."""
import hunt_loop as h

h.status("hunt start")
seen = []
last = ""
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
    "backward": "backward",
}


def fresh() -> str:
    text = h.console()
    at = max(text.rfind(">> 'look'"), text.rfind(">> 'backward'"), text.rfind(">> 'north'"),
             text.rfind(">> 'south'"), text.rfind(">> 'east'"), text.rfind(">> 'west'"),
             text.rfind(">> 'northeast'"), text.rfind(">> 'northwest'"),
             text.rfind(">> 'southeast'"), text.rfind(">> 'southwest'"))
    chunk = text[at:] if at >= 0 else text[-2000:]
    return h.plain(chunk)


def exits_of(room: str) -> list[str]:
    low = room.lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return []
    blob = " ".join(room[at:].splitlines()[:4]).lower().split(">")[0]
    found = []
    for direction in h.DIRS + ["backward", "out"]:
        if h.re.search(rf"\b{direction}\b", blob):
            found.append(direction)
    return found


def signature(room: str) -> str:
    """Unique street sentence. The shared night-time closer is on every Filigree room."""
    low = " ".join(room.lower().split())
    at = low.rfind("obvious exit")
    body = low[:at] if at >= 0 else low
    cut = body.rfind("a number of people")
    if cut < 0:
        cut = len(body)
    return body[max(0, cut - 140):cut]


def choose(text: str, exits: list[str]) -> str:
    if any(bad in text for bad in ("blood alley", "unseen university", "all jolson", "fools' guild")):
        h.halt("forbidden room")
    if "mended drum" in text and "outside" not in text and "just outside" not in text and "street" not in text:
        h.halt("inside the drum")
    if "hatchett" in text or ("headquarters" in text and "entrance" in text and "training" not in text):
        return ""
    if "herringbone" in text or "potion shop" in text:
        return "backward"
    if "welcome soap" in text and "cheapside" not in text:
        if "east" in exits:
            return "east"
        if "southeast" in exits:
            return "southeast"
        h.halt(f"welcome soap exits={exits}")
    if "cheapside" in text and "welcome soap" in text:
        return "northeast"
    if "cheapside" in text and "filigree" in text:
        return "east"
    if "mended drum" in text or "just outside" in text or "three pubs" in text or "crossroads is busy" in text:
        return "east"
    if "queen shelox" in text or "strange-looking shop" in text:
        return "east"
    if "filigree" in text and "peasant" in text:
        return "east"
    if "northwest corner" in text and "peasant" in text:
        return "northeast"
    if "lower broadway" in text and "peasant" in text:
        return "east"
    if "patrician" in text and "gate" in text:
        return "southwest"
    if "locked" in text and "gate" in text:
        return "northeast"
    if "northeastern" in text and "peasant" in text:
        return "east"
    if "peach pie" in text and ("turnwise" in text or "junction" in text):
        return "east"
    if "bearhugger" in text:
        return "southeast"
    if "northwestern extreme" in text:
        return "northwest"
    if "maul" in text and "turnwise" in text:
        return "southeast"
    if "turnwise" in text and "southeast" in exits:
        return "southeast"
    if "upper broadway" in text and "southwest" in exits:
        return "southwest"
    if "filigree" in text:
        if "takes a turn" in text and "northeast" in exits:
            return "northeast"
        if "east" in exits:
            return "east"
    h.halt(f"no rule exits={exits} :: {' '.join(text.split())[:240]}")
    return ""


for n in range(36):
    h.send("look")
    room = fresh()
    if "obvious exit" not in room.lower():
        h.halt("dark or no exits :: " + " ".join(room.split())[:200])
    if "hatchett" in room.lower() or (
        "headquarters" in room.lower() and "entrance" in room.lower() and "training" not in room.lower()
    ):
        h.status("at guild trainer")
        print("AT GUILD")
        raise SystemExit(0)
    sig = signature(room)
    if sig in seen:
        h.halt("repeated room :: " + sig[:140])
    seen.append(sig)
    found = exits_of(room)
    h.fight_room(room)
    step = choose(room.lower(), found)
    if not step:
        print("AT GUILD")
        raise SystemExit(0)
    if step not in found:
        h.halt(f"missing {step} exits={found}")
    if last and step == BACK.get(last) and step == "backward":
        h.halt("backward loop")
    chunk = h.send(step)
    if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?", "it's dark", "it is dark")):
        h.halt(f"blocked {step}")
    h.status(f"{n} {step}")
    print(f"{n} {step} exits={found}")
    last = step

h.halt("too many steps")
