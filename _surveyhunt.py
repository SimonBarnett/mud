"""Survey toward Robert Hatchett, then follow the saved shortest path."""
import time
import route_graph as g
import hunt_loop as h

GOAL = "Palace Guard headquarters entrance"
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}
steps = []


def room_text() -> str:
    h.send("look")
    for _ in range(8):
        text = h.console()
        at = text.rfind(">> 'look'")
        chunk = text[at if at >= 0 else 0:]
        nl = chunk.find("\n")
        room = h.plain(chunk[nl + 1:] if nl >= 0 else chunk)
        if "obvious exit" in room.lower():
            return room
        if "return to continue" in room.lower():
            h.send("[[BLANK]]")
        time.sleep(0.4)
    h.halt("no room after look")
    return ""


def exits_of(room: str) -> list[str]:
    low = room.lower()
    at = low.rfind("obvious exit")
    blob = " ".join(room[at:].splitlines()[:4]).lower().split(">")[0]
    found = []
    for direction in h.DIRS:
        if h.re.search(rf"\b{direction}\b", blob):
            found.append(direction)
    return found


def room_name(room: str) -> str:
    named = g.identify(room)
    if named:
        return named
    for sentence in g.room_sentences(room):
        if sentence.startswith("the land is lit"):
            continue
        if g.usable(sentence[:180]):
            return sentence[:180]
    return ""


def arrived(room: str) -> bool:
    low = room.lower()
    if "training area" in low or "message room" in low:
        return False
    return "robert hatchett" in low or (
        "headquarters" in low and "entrance" in low
    )


def survey_step(room: str, exits: list[str]) -> str:
    low = room.lower()
    if "blood alley" in low or "unseen university" in low or "fools' guild" in low:
        h.halt("forbidden room")
    if "all jolson" in low and "southeast" in exits:
        return "southeast"
    rules = (
        ("gate to the patrician", "southwest"),
        ("patrician's palace gate", "southwest"),
        ("northwestern extreme", "northwest"),
        ("bearhugger", "southeast"),
        ("peach pie", "east"),
        ("takes a turn", "northeast"),
        ("enters peasant", "east"),
        ("northwest corner", "northeast"),
        ("lower broadway", "east"),
        ("riff-raff", "northeast"),
        ("firmly locked", "northeast"),
        ("northeastern corner", "east"),
        ("northeast corner", "east"),
        ("extends north and southwest", "southwest"),
        ("extends northwest towards the maul", "south"),
        ("upper broadway fork", "southwest"),
        ("maul", "southeast"),
        ("turnwise", "southeast"),
        ("upper broadway", "southwest"),
        ("assassins' guild", "northeast"),
        ("queen shelox", "east"),
        ("three pubs", "east"),
        ("mended drum", "east"),
        ("filigree", "east"),
    )
    for phrase, direction in rules:
        if phrase in low and direction in exits:
            return direction
    h.halt(f"no survey exit {exits} :: {' '.join(low.split())[:220]}")
    return ""


def remember(src: str, direction: str, dest: str, dest_exits: list[str]) -> None:
    if not (g.usable(src) and g.usable(dest)):
        h.status(f"skip save {direction}")
        return
    g.save_room(src, {direction: dest})
    back = BACK.get(direction)
    if back and back in dest_exits:
        g.save_room(dest, {back: src})
    h.status(f"saved {direction} {dest[:60]}")


h.status("survey hunt")
for n in range(32):
    room = room_text()
    if arrived(room):
        h.status("at guild trainer")
        print("AT GUILD")
        break
    name = room_name(room)
    if not name:
        h.halt("unnamed room")
    found = exits_of(room)
    h.fight_room(room)
    path = g.shortest(name, GOAL) if g.identify(room) else None
    if path:
        step = path[0][0]
        h.status(f"db {step}")
    else:
        step = survey_step(room, found)
        h.status(f"survey {step}")
    if step not in found:
        h.halt(f"missing {step} exits={found}")
    h.send(step)
    nxt = room_text()
    if "obvious exit" not in nxt.lower():
        h.halt(f"no room after {step}")
    dest = room_name(nxt)
    if not dest:
        h.halt("unnamed dest")
    remember(name, step, dest, exits_of(nxt))
    steps.append((step, dest[:180]))
    print(f"{n} {step} -> {dest[:80]}")
    if arrived(nxt):
        print("AT GUILD")
        break
else:
    h.halt("too many steps")

if steps:
    import disc_db
    disc_db.save_route(
        "filigree-to-guild",
        steps,
        "Surveyed walk to Robert Hatchett at the Palace Guard entrance",
        "guild trainer",
        "Ends at the headquarters entrance. Does not enter the courtyard.",
    )
    print(f"ROUTE {len(steps)}")
