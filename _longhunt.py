"""Deterministic long hunt on the saved hq-street-circuit.

Each step is the saved direction. A step that is not a printed exit stops
the hunt. The saved route is not rewritten.
"""
import sys

import disc_db
import hunt_loop as h
import _circhunt as circ

ROUTE = "hq-street-circuit"
LOG = circ.h.ROOT / "longhunt.log"
BAD_ROOM = (
    "entrance hall of the magical supplies",
    "hallway of the magical supplies",
    "ground floor hallway of the magical supplies",
    "great hall of unseen",
    "the octangle",
    "leatherworking tent",
    "blood alley",
    "inside the mended drum",
    "main bar of the mended drum",
    "cabbage field",
    "small courtyard extends",
    "huge forge sitting",
    "retail part of the armoury",
    "watch house",
)


def log(line: str) -> None:
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def here() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def look() -> str:
    h.send("look")
    return here()


def load():
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction
            FROM dbo.route r
            JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            ROUTE,
        )
        return [row[0] for row in cur.fetchall()]


def at_hq(room: str) -> bool:
    low = " ".join(room.lower().split())
    return "entrance to the headquarters" in low and "robert hatchett" in low


def forbidden(room: str) -> str:
    low = " ".join(room.lower().split())
    for phrase in BAD_ROOM:
        if phrase in low:
            return phrase
    return ""


def in_store(room: str) -> bool:
    return circ.in_gen_store(room) or circ.in_filigree_store()


def main() -> None:
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    steps = load()
    LOG.write_text("", encoding="utf-8")
    log(f"LONG {ROUTE} steps={len(steps)} start={start}")
    room = look()
    if "obvious exit" not in room.lower():
        log("FAULT no room")
        raise SystemExit(2)
    if start == 0 and not at_hq(room):
        log("FAULT not at Hatchett")
        raise SystemExit(2)

    i = start
    while i < len(steps):
        step = steps[i]
        room = look()
        if "obvious exit" not in room.lower():
            log(f"FAULT no room before {i + 1}")
            raise SystemExit(2)
        bad = forbidden(room)
        if bad:
            log(f"FAULT left the street {bad}")
            raise SystemExit(2)

        low = room.lower()
        if at_hq(room) and step != "northeast" and i + 1 != len(steps):
            log(f"FAULT {i + 1} {step} is not an exit from headquarters")
            raise SystemExit(2)
        if step == "east" and "eastern edge" in low and "sator" in low:
            log(f"FAULT {i + 1} east would enter the emporium")
            raise SystemExit(2)
        if (
            step == "west"
            and "this is the centre of sator square" in low
            and "unseen university" in low
        ):
            log(f"FAULT {i + 1} west would enter the university")
            raise SystemExit(2)
        if at_hq(room) and step in ("northwest", "southwest") and i + 1 != len(steps):
            log(f"FAULT {i + 1} {step} leaves the entrance")
            raise SystemExit(2)

        pair = h.hp_pair(h.console()[-4000:])
        state = "ok"
        if in_store(room):
            state = "store"
        elif pair and pair[0] * 10 < pair[1] * 3:
            state = "low"
            log(f"skip fight hp {pair[0]}/{pair[1]}")
        else:
            ids = h.living_ids(room)
            if ids and "troll" in ids[0].lower():
                state = "skip"
                log(f"skip {ids[0]}")
            else:
                ended = h.fight_room(room)
                if ended == "bail":
                    state = "bail"
                elif ended == "fled":
                    state = "fled"
                room = look()

        if state == "bail":
            for _ in range(3):
                if i >= len(steps):
                    break
                step = steps[i]
                room = look()
                found = h.exits_of(room)
                if step not in found:
                    log(f"FAULT bail {i + 1} {step} not in {found}")
                    raise SystemExit(2)
                h.send(step)
                i += 1
                log(f"{i} {step} bail")
            continue

        if in_store(room):
            circ.sell_loot()
            room = look()

        found = h.exits_of(room)
        if step not in found:
            log(f"FAULT {i + 1} {step} not in {found}")
            raise SystemExit(2)
        h.send(step)
        i += 1
        log(f"{i} {step} {state}")

    room = look()
    if at_hq(room):
        log("CIRCUIT DONE")
        return
    log("FAULT circuit ended away from Hatchett")
    raise SystemExit(2)


if __name__ == "__main__":
    main()
