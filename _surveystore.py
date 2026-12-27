"""Survey the streets to the Filigree general store and save the route."""
import re
import disc_db
import hunt_loop as h
import route_graph as g

BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}
ROUTE = "leather-to-general-store"


def look() -> str:
    h.send("look", timeout=25)
    text = h.console()
    at = text.rfind(">> 'look'")
    room = h.plain(text[at:] if at >= 0 else text[-3000:])
    return "\n".join(line for line in room.splitlines() if not line.startswith(">>"))


def words(room: str) -> str:
    return re.sub(r"[^a-z ]+", " ", room.lower())


def room_name(room: str) -> str:
    named = g.identify(room)
    if named:
        return named
    for sentence in g.room_sentences(room):
        if sentence.startswith(("the land is lit", "queued", "it is a ")):
            continue
        if g.usable(sentence[:180]):
            return sentence[:180]
    return ""


def choose(low: str, exits: list[str], came: str) -> str:
    if "quaint" in low and "filigree" in low:
        return ""
    back = BACK.get(came, "")
    forward = [e for e in exits if e != back] or list(exits)
    if any(bad in low for bad in ("blood alley", "unseen university", "fools' guild", "fools guild")):
        return ""
    if "leatherworking" in low or "tanned hides" in low:
        return "east" if "east" in exits else ""
    if (
        "filigree" in low
        and "south" in exits
        and any(k in low for k in ("crowded", "forcing", "two shop", "quaint"))
    ):
        return "south"
    if "west side of the plaza" in low and "south" in exits:
        return "south"
    if "southwest side" in low and "plaza" in low and "west" in exits:
        return "west"
    rules = (
        ("mended drum", "west"),
        ("seven guilds", "west"),
        ("three pubs", "west"),
        ("queen shelox", "west"),
        ("strange looking shop", "west"),
        ("assassins", "west"),
        ("enters peasant", "southwest"),
        ("peach pie", "west"),
        ("bearhugger", "northwest"),
        ("extends northwest towards the maul", "south"),
        ("extends north and southwest", "southwest"),
        ("maul", "southwest"),
        ("turnwise", "northwest"),
        ("peasant", "west"),
        ("filigree", "west"),
    )
    for phrase, direction in rules:
        if phrase in low and direction in exits and direction != back:
            return direction
        if phrase in low and direction in exits and len(exits) == 1:
            return direction
    prefer = []
    if "maul" in low:
        prefer = ["southwest", "west", "south"]
    elif "turnwise" in low or "peach" in low or "bearhugger" in low:
        prefer = ["northwest", "west", "southwest"]
    elif "peasant" in low:
        prefer = ["west", "southwest", "south"]
    elif "filigree" in low:
        prefer = ["west", "southwest"]
    elif "plaza" in low:
        prefer = ["south", "southwest", "west"]
    for direction in prefer:
        if direction in forward and not (direction == "east" and "jolson" in low):
            return direction
    if len(forward) == 1:
        return forward[0]
    return ""


def remember(src: str, direction: str, dest: str, dest_exits: list[str]) -> None:
    if not (src and dest and g.usable(src) and g.usable(dest)):
        print("skip save", direction, flush=True)
        return
    g.save_room(src, {direction: dest})
    back = BACK.get(direction)
    if back and back in dest_exits:
        g.save_room(dest, {back: src})
    print("saved", direction, dest[:70].replace("\n", " "), flush=True)


def load_steps():
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction, s.note
            FROM dbo.route r
            JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            ROUTE,
        )
        return [(row[0], row[1] or "") for row in cur.fetchall()]


came = "southwest"
steps = load_steps()
for n in range(42):
    room = look()
    low = words(room)
    exits = h.exits_of(room)
    if "quaint" in low and "filigree" in low:
        print("ARRIVED", flush=True)
        break
    step = choose(low, exits, came)
    src = room_name(room)
    print(f"{n} EXITS {exits} -> {step or 'HALT'} | {(src or low)[:120]}", flush=True)
    if not step or step not in exits:
        print("HALT", flush=True)
        break
    chunk = h.send(step, timeout=25).lower()
    if any(bad in chunk for bad in ("what?", "can't go", "cannot go")):
        print("BLOCKED", step, flush=True)
        break
    dest_room = look()
    dest = room_name(dest_room)
    remember(src, step, dest, h.exits_of(dest_room))
    steps.append((step, (dest or "")[:180]))
    came = step
else:
    print("STOP", flush=True)

if steps:
    disc_db.save_route(
        ROUTE,
        steps,
        "Survey from the leather tent to the Filigree general store. Streets, then south into the shop.",
        "filigree general store",
        "Starts at the leatherworking tent. Ends in the quaint Filigree Street store.",
    )
    print("SAVED", len(steps), flush=True)
