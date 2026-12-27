"""First lap: Turnwise, Broken Moons, Sator Square, the lumpy bit, then reverse.

Each step is taken only when it is on the latest obvious-exits line.
The direction list is appended to survey-path.txt.
Street fights use hunt_loop's consider rules.
"""
import re
import time

import hunt_loop as h

PATH = h.ROOT / "survey-path.txt"
GOALS = (
    "turnwise broadway",
    "plaza of broken moons",
    "sator square",
    "lumpy",
)
REV = {
    "north": "south", "south": "north",
    "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
    "up": "down", "down": "up",
}
# Room phrase, direction that must not be taken.
SKIP_STEP = (
    ("northwestern extreme of upper broadway", "northwest"),
    ("gibbet", "north"),
    ("mended drum", "north"),
    ("fools' guild", "west"),
    ("joculators", "west"),
    ("post office", "southwest"),
    ("gates to the palace", "northeast"),
    ("brass", "northwest"),
    ("jolson", "east"),
    ("entrance to the patrician", "west"),
    ("pub to the southeast", "southeast"),
    ("gates of unseen", "west"),
    ("food shop", "southeast"),
    ("wine shop", "west"),
    ("cheerful red", "south"),
    ("new hall sits", "south"),
    ("tall wall that encircles", "west"),
    ("tall wall that encloses", "west"),
    ("inner wall of the main campus", "west"),
    ("spired dormitories", "south"),
)


def body_of(_room: str) -> str:
    """Room prose before the latest exit line. latest_room can start too late."""
    low = h.plain(h.console()).lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return " ".join(low[-900:].split())
    return " ".join(low[max(0, at - 2200):at].split())


def arrived(body: str, phrase: str) -> bool:
    at = body.rfind(phrase)
    if at < 0:
        return False
    pre = body[max(0, at - 80):at]
    tight = body[max(0, at - 18):at]
    if any(word in tight for word in (" and ", "between ", "south of ", "north of ", "east of ", "west of ")):
        return False
    return not any(word in pre for word in ("toward", "to the", "distance", "leads", "leading", "connects"))


def toward(body: str, phrase: str, found: list[str]) -> str:
    at = body.rfind(phrase)
    if at < 0:
        return ""
    span_from = max(0, at - 70)
    span = body[span_from:at + len(phrase) + 50]
    best = []
    for direction in found:
        for match in re.finditer(rf"\b{direction}\b", span):
            best.append((abs((span_from + match.start()) - at), direction))
    if not best:
        return ""
    best.sort()
    if len(best) > 1 and best[0][0] == best[1][0] and best[0][1] != best[1][1]:
        return ""
    return best[0][1]


def along_road(body: str, found: list[str], back: str) -> str:
    """The direction the road leads, excluding the way we came and a side door."""
    cut = len(body)
    for marker in (" lies", " off to"):
        at = body.find(marker)
        if at >= 0:
            cut = min(cut, at)
    lead = max(body.rfind(word, 0, cut) for word in ("lead", "runs", "curves"))
    if lead < 0:
        return ""
    window = body[lead:lead + 70]
    dirs = [direction for direction in found if direction != back and re.search(rf"\b{direction}\b", window)]
    if len(dirs) == 1:
        return dirs[0]
    return ""


def forbidden(body: str, step: str) -> bool:
    return any(phrase in body and step == direction for phrase, direction in SKIP_STEP)


def place_name(body: str) -> str:
    """Distinctive room title. The latest matching sentence is this room."""
    if "euphrasy street" in body or "endless street" in body or "vagabond street" in body:
        if "euphrasy street" in body:
            phrase = "euphrasy street"
        elif "this is the" in body and "vagabond street" in body:
            phrase = "vagabond street"
        elif "endless street" in body:
            phrase = "endless street"
        else:
            phrase = "vagabond street"
        at = body.rfind(phrase)
        words = []
        for word in body[at:].split(".")[0].split():
            cleaned = "".join(ch for ch in word if ch.isalpha() or ch == "'")
            if cleaned:
                words.append(cleaned)
        if words:
            return " ".join(words)[:160]
    phrases = (
        "middle of the fronts",
        "perfect place for a relaxing stroll",
        "nestled in between the pieces of wall",
        "opens out into the barbican plaza",
        "temple of sandelfon to the northeast",
        "crumbling and archaic decay of the barbican",
        "this end of the street of small gods",
        "street of small gods joins from the south",
        "south side of the plaza of broken moons is marked",
        "southeast corner of the plaza",
        "eastern side of plaza of broken moons",
        "escape route to the east along hopper",
        "somewhere in the large commercial area",
        "plaza of broken moons is all around",
        "maze of stalls",
        "northeastern corner of the fronts",
        "quite nearby is a",
        "middle of unreal estate",
        "northeast corner of unreal estate",
        "southeasternmost part of unreal estate",
        "washer way just off unreal estate",
        "washer way continues to the northwest",
        "washer way runs straight",
        "southern edge of unreal estate",
        "unreal estate spreads out in all directions",
        "corner dormitories extend their wall",
        "low wall which squats",
        "low wall that surrounds the front lawns",
        "edge of the front lawns of new hall",
        "northwestern corner of the wall that encloses",
        "western end of the long plaza",
        "graceful sweep of water bridge",
        "skirting the muddy brown ankh",
        "directly north of the spired",
        "plaza along the fronts continues",
        "quite the crossroads",
        "eastern end of the plaza",
        "northeastern gate of the unseen university",
        "northwest corner of unreal estate",
        "western edge of unreal estate",
        "unreal estate and sator square brush",
        "northeastern corner of sator square",
        "eastern part of the centre of sator square",
        "southeast corner of sator square",
        "southwestern corner of sator square",
        "western edge of sator square",
        "northwestern corner of sator square",
        "narrow alley that joins sator square",
        "spiked wall of the unseen university",
        "great vaulted arch that leads between sator square",
        "northern edge of sator square",
        "western part of the centre of sator square",
        "southern edge of sator square",
        "northeastern portion of the cham",
        "east side of the cham",
        "southeastern portion of the cham",
        "southwestern portion of the cham",
        "huge open area where the plaza of broken moons combines",
        "northwest corner of the plaza of broken moons",
        "middle of the plaza of broken moons",
        "southwestern boundary of the plaza",
        "southwest side of the plaza",
        "northeastern end of the maul",
        "middle of the maul",
        "middle of a wide road known as the maul",
        "lower broadway enters peasant parade",
        "big pillory",
        "northwest corner of peasant parade",
        "northeast corner of peasant parade",
        "filigree street enters peasant parade",
        "turnwise broadway",
        "peach pie",
        "gibbet",
    )
    hits = [phrase for phrase in phrases if phrase in body]
    if hits:
        return max(hits, key=body.rfind)
    text = " ".join(body.split())
    stub = text.rfind("there are ")
    if stub > len(text) - 30:
        text = text[:stub]
    bits = [bit.strip(" .") for bit in text.split(".") if bit.strip(" .")]
    for bit in reversed(bits):
        if bit.startswith("it is a ") or bit.startswith("several groups"):
            continue
        return bit[:160]
    return "unknown room"


def map_here(body: str, found: list[str], came_from: tuple[str, str] | None) -> str:
    """Write this room's exits and floor items. Link the step that entered it."""
    import disc_db
    name = place_name(body)
    exits = {direction: "" for direction in found}
    items = [(item, "floor") for item in h.floor_items(h.latest_room(h.console()))]
    disc_db.save_place(name, exits, items)
    if came_from:
        disc_db.save_place(came_from[0], {came_from[1]: name}, [])
    h.status(f"map {name} exits={found}")
    return name


def go(step: str, found: list[str], note: str) -> None:
    if step not in found:
        h.halt(f"missing {step} exits={found} {note}")
    chunk = h.send(step)
    if "can't go" in chunk.lower() or "cannot go" in chunk.lower() or "doesn't work" in chunk.lower():
        h.halt(f"blocked {step}")
    with PATH.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(step + "\n")
    h.status(f"path {step} {note}")
    try:
        import disc_db
        lines = [line.strip() for line in PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
        disc_db.save_route(
            "turnwise-plaza-survey",
            [(line, note) for line in lines],
            "First circuit toward Turnwise Broadway, Plaza of Broken Moons, Sator Square, and the lumpy bit.",
            "street survey",
            "Steps are appended only after the exit was on the obvious-exits line.",
        )
    except Exception as exc:
        h.status(f"db {exc}")


def main() -> None:
    disk = []
    if PATH.exists():
        disk = [line.strip() for line in PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    PATH.write_text("", encoding="utf-8")
    taken = list(disk)
    if disk:
        PATH.write_text("\n".join(disk) + "\n", encoding="utf-8")
    taken_name = ""
    taken_step = ""
    seeded = bool(disk)
    goal = 0
    seen = []
    for _ in range(36):
        if h.act_here() == "left":
            h.halt("one exit off the route")
        room = h.latest_room(h.console())
        found = h.exits_of(room)
        body = body_of(room)
        try:
            came = (taken_name, taken_step) if taken_name else None
            taken_name = map_here(body, found, came)
        except Exception as exc:
            h.status(f"db {exc}")
            taken_name = place_name(body)
        if not seeded and "northern edge of sator square" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north", "north", "northeast",
                "southeast", "north", "north", "north", "north", "north", "north", "north",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "western part of the centre of sator square" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north", "north", "northeast",
                "southeast", "north", "north", "north", "north", "north", "north",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "southern edge of sator square" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north", "north", "northeast",
                "southeast", "north", "north", "north", "north", "north",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "northeastern portion of the cham" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north", "north", "northeast",
                "southeast", "north", "north", "north", "north",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "east side of the cham" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north", "north", "northeast",
                "southeast", "north", "north",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "wide expanse of the cham" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north", "north", "northeast",
                "southeast",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "northwest corner of the plaza of broken moons" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north", "north",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "middle of the plaza of broken moons" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast", "north",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "southwestern boundary of the plaza" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east", "north", "southeast",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "southwest side of the plaza" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
                "north", "east",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "northeastern end of the maul" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east", "northeast",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "enterprising merchant" in body and "wide road known as the maul" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast", "east",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "plaza is to the east" in body:
            prior = [
                "northeast", "east", "east", "north", "northeast", "east", "east", "east",
                "southeast", "southeast", "southeast", "northeast",
            ]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "the maul" in body and "turnwise broadway" in body:
            prior = ["northeast", "east", "east", "north", "northeast", "east", "east", "east", "southeast", "southeast"]
            taken.extend(prior)
            PATH.write_text("\n".join(prior) + "\n", encoding="utf-8")
            seeded = True
        elif not seeded and "jolson" in body:
            taken.extend(["northeast", "east", "east", "north", "northeast", "east", "east", "east"])
            PATH.write_text(
                "northeast\neast\neast\nnorth\nnortheast\neast\neast\neast\n",
                encoding="utf-8",
            )
            seeded = True
        elif not seeded and "peach pie" in body and "turnwise broadway" in body:
            taken.extend(["northeast", "east", "east", "north", "northeast", "east", "east"])
            PATH.write_text("northeast\neast\neast\nnorth\nnortheast\neast\neast\n", encoding="utf-8")
            seeded = True
        elif not seeded and "lower broadway enters peasant parade" in body:
            taken.extend(["northeast", "east", "east", "north"])
            PATH.write_text("northeast\neast\neast\nnorth\n", encoding="utf-8")
            seeded = True
        elif not seeded and "big pillory" in body:
            taken.extend(["northeast", "east", "east"])
            PATH.write_text("northeast\neast\neast\n", encoding="utf-8")
            seeded = True
        elif not seeded and "northwest corner of peasant parade" in body:
            taken.extend(["northeast", "east"])
            PATH.write_text("northeast\neast\n", encoding="utf-8")
            seeded = True
        elif not seeded and "filigree street enters peasant parade" in body:
            taken.append("northeast")
            PATH.write_text("northeast\n", encoding="utf-8")
            seeded = True
        for index, phrase in enumerate(GOALS):
            if arrived(body, phrase) and goal < index + 1:
                h.status(f"at {phrase}")
                goal = index + 1
        if goal >= len(GOALS):
            break
        mark = body[:180]
        if seen.count(mark) >= 2:
            h.halt(f"loop before {GOALS[goal]} exits={found}")
        seen.append(mark)
        # Step rules see only this room. The previous exit line is still inside the window.
        body = body.split("obvious exit")[-1][-900:]
        step = toward(body, GOALS[goal], found)
        if not step and "narrow alley that joins sator square" in body and "south" in found:
            # South is the archway back to Sator Square. East and west are not exits.
            step = "south"
        if not step and "spiked wall of the unseen university" in body and "south" in found:
            step = "south"
        if not step and "great vaulted arch" in body and "south" in found:
            # South is Sator Square. North is the University grounds.
            step = "south"
        if not step and "corner dormitories extend their wall" in body and "northeast" in found:
            # Northeast is toward the gate into Unreal Estate. West returns along the wall.
            step = "northeast"
        if not step and "low wall which squats" in body and "corner dormitories" not in body and "north" in found:
            # East is the corner dormitories already walked. North leaves the wall.
            step = "north"
        if not step and "low wall that surrounds the front lawns" in body and "northeast" in found:
            # Northwest returns to the middle of the Fronts. North returns to the spired front.
            step = "northeast"
        if not step and "edge of the front lawns of new hall" in body and "north" in found:
            # East loops along the lawn wall. West returns to the corner.
            step = "north"
        if not step and "northwestern corner of the wall that encloses" in body and "east" in found:
            # North returns to the west end of the plaza. East follows the New Hall wall.
            step = "east"
        if not step and "western end of the long plaza" in body and "southeast" in found:
            # South is the lawn wall already walked. Northeast returns to Water Bridge. West is the campus wall.
            step = "southeast"
        if not step and "graceful sweep of water bridge" in body and "southeast" in found:
            # East returns to the corner. Southwest is the western end. West is the campus wall and south is New Hall.
            step = "southeast"
        if not step and "skirting the muddy brown ankh" in body and "west" in found:
            # West follows the balustrade. South returns toward New Hall.
            step = "west"
        if not step and "directly north of the spired" in body and "southeast" in found:
            # South is the lawn wall already walked. West is the campus wall.
            step = "southeast"
        if not step and "quite the crossroads" in body and "northeast" in found:
            # West is the New Hall front already walked. East returns to the gate.
            step = "northeast"
        if not step and "eastern end of the plaza" in body and "west" in found:
            # West continues along the Fronts. East returns through the gate.
            step = "west"
        if not step and "middle of the fronts" in body and "east" in found:
            # North is Water Bridge. South returns to the lawn. West is the western end.
            step = "east"
        if not step and "perfect place for a relaxing stroll" in body and "west" in found:
            # East returns to the corner. West follows the balustrade.
            step = "west"
        if not step and "northeastern corner of the fronts" in body and "west" in found:
            # Southeast is the gate we just left. West follows the balustrade.
            step = "west"
        if not step and "northeastern gate of the unseen university" in body and "northwest" in found:
            # West is the Fronts plaza already walked. Southwest returns to New Hall's corner.
            step = "northwest"
        if not step and "western edge of unreal estate" in body and "north" in found:
            # South is the way back. North follows the University wall.
            step = "north"
        if not step and "brush their" in body and "north" in found:
            # North is the unwalked exit. Southwest returns to Sator Square.
            step = "north"
        if not step and "quite nearby is a" in body and "west" in found:
            # East is the way back. West continues toward the Sator Square junction.
            step = "west"
        if not step and "connects to sator square" in body and "west" in found:
            # West is the named connection toward Sator Square.
            step = "west"
        if not step and "middle of unreal estate" in body and "south" in found:
            # The estate stretches south. East returns to the northeast corner.
            step = "south"
        if not step and "northeast corner of unreal estate" in body and "west" in found:
            # West stays on the estate. South returns to the southern edge.
            step = "west"
        if not step and "southeasternmost part of unreal estate" in body and "west" in found:
            # West stays in the estate. Southeast is Washer Way. East is the river.
            step = "west"
        if not step and "just off unreal estate" in body and "northwest" in found:
            # Northwest is Unreal Estate. South is the red house.
            step = "northwest"
        if not step and "washer way runs straight" in body and "northwest" in found:
            # Northwest returns toward Unreal Estate. West is the wine shop.
            step = "northwest"
        if not step and "leads off southeast" in body and "southeast" in found:
            # The estate corner names Washer Way to the southeast.
            step = "southeast"
        if not step and "odd area known as" in body and "northeast" in found:
            # The corner names northeast as the way into Unreal Estate.
            step = "northeast"
        if not step and "eastern part of the centre of sator square" in body and "northeast" in found:
            # Southwest is the way back. Northeast continues across the square.
            step = "northeast"
        if not step and "southeast corner of sator square" in body and "northeast" in found:
            # Northeast stays on the square. Southeast is the food shop.
            step = "northeast"
        if not step and "southwestern corner of sator square" in body and "east" in found:
            # East continues along the square. South returns to the Cham.
            step = "east"
        if not step and "western edge of sator square" in body and "south" in found:
            # South continues along the square. West is the University gates.
            step = "south"
        if not step and "northwestern corner of sator square" in body and "south" in found:
            # South stays on the square. East returns to the northern edge.
            step = "south"
        if not step and "northern edge of sator square" in body and "west" in found:
            # West is toward the northwest corner. North is Water Street into the University.
            step = "west"
        if not step and "southern edge of sator square" in body and "east" in found:
            # East continues along the south side. North returns to the centre.
            step = "east"
        if not step and "just south of sator" in body and "north" in found:
            step = "north"
        if not step and "north towards sator" in body and "north" in found:
            step = "north"
        if not step and "continues north and west" in body and "north" in found:
            # Southeastern Cham. South returns to the Plaza. Do not cross the park west.
            step = "north"
        if not step and "wide expanse of the cham" in body and "north" in found:
            # The Cham is named to the north. Northwest is back toward the plaza corner.
            step = "north"
        if not step and "southwestern portion of the cham" in body and "north" in found:
            # The Cham continues north toward Sator Square. South returns to the Plaza.
            step = "north"
        if not step and "plaza lies" in body and "southeast" in found and "pub" not in body:
            at = body.rfind("plaza lies")
            if "southeast" in body[at:at + 40]:
                step = "southeast"
        if not step and "cham can be entered" in body and "northeast" in found:
            # The Cham is the named way off the northwest corner toward Sator Square.
            step = "northeast"
        if not step and "practically all directions" in body and "north" in found:
            # Middle of the Plaza. South is the way back. North continues toward the Cham.
            step = "north"
        if not step and "stretches away to the north" in body and "north" in found:
            step = "north"
        if not step and "stretches north and east" in body and "north" in found:
            # Survey the plaza. The stall door is not a street.
            step = "north"
        if not step and "pub to the southeast" in body and "north" in found:
            # Southeast is the pub. North stays on the Maul toward the Plaza.
            step = "north"
        if not step and "enterprising merchant" in body and "northeast" in found:
            # West returns to Broadway. The stall door is not a street exit.
            step = "northeast"
        if not step and "plaza is to the east" in body and "east" in found:
            step = "east"
        if not step and "jolson" in body and "southeast" in found:
            # East is All Jolson's. The road leads southeast.
            step = "southeast"
        if not step and "peach pie" in body and "turnwise broadway" in body and "east" in found:
            # North is Peach Pie Street. East is Turnwise Broadway curving on.
            step = "east"
        if not step and "gibbet" in body and "east" in found:
            # North from the gibbet is the Street of Alchemists. East continues toward Turnwise.
            step = "east"
        if not step and "lower broadway enters peasant parade" in body and "northeast" in found:
            # Northwest is the Brass Bridge. Northeast is the north end of the parade.
            step = "northeast"
        if not step and "big pillory" in body and "north" in found:
            # The parade continues north. Northeast is the palace gate.
            step = "north"
        if not step and "northeast corner of peasant parade" in body and "east" in found:
            # East from this corner is the Peach Pie / Turnwise junction.
            step = "east"
        if not step and "northwest corner of peasant parade" in body and "east" in found:
            # West returns to Filigree. East continues toward Turnwise.
            step = "east"
        if not step and "filigree street enters peasant parade" in body and "east" in found:
            # South is the Assassins' front. East continues the parade.
            step = "east"
        if not step and goal == 0 and "assassin" in body and "northeast" in found:
            step = "northeast"
        if not step:
            back = REV[taken[-1]] if taken else ""
            step = along_road(body, found, back)
        if not step or forbidden(body, step):
            h.halt(f"no exit toward {GOALS[goal]} exits={found}")
        go(step, found, GOALS[goal])
        taken.append(step)
        taken_step = step
        time.sleep(0.2)
    else:
        h.halt("survey did not reach the lumpy bit")
    h.status("reverse")
    for step in reversed(taken):
        back = REV[step]
        if h.act_here() == "left":
            h.halt("one exit on the way back")
        found = h.exits_of(h.latest_room(h.console()))
        go(back, found, "back")
    h.act_here()
    h.status("survey closed")


if __name__ == "__main__":
    main()
