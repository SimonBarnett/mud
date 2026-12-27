"""Saved Lolinda-to-Sartorn steps. Hunt. Stop on the street outside the scabbard shop."""
import disc_db
import _wayhunt as w


def here() -> str:
    text = w.h.plain(w.h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def look() -> str:
    room = here()
    if "obvious exit" not in room.lower():
        w.h.send("look")
        room = here()
    return room


def steps():
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT direction FROM dbo.route_step s
            JOIN dbo.route r ON r.route_id = s.route_id
            WHERE r.name = ? ORDER BY step_no
            """,
            "lolinda-to-sartorn",
        )
        return [row[0] for row in cur.fetchall()]


def main() -> None:
    saved = w.load()
    for direction in steps():
        room = look()
        low = room.lower()
        if "scabbard" in low and "endless" in low:
            print("HIT sartorn street")
            return
        if "you are at the widdershins gate" in low:
            print("HIT widdershins")
            return
        state = "shop" if "lolinda" in low else w.hunt_here()
        room = look()
        found = w.h.exits_of(room)
        low = room.lower()
        if "scabbard" in low and "endless" in low:
            print("HIT sartorn street")
            return
        if direction not in found and not (direction == "southeast" and "one obvious exit: southeast" in low):
            print(f"FAULT {direction} not in {found}")
            return
        chunk = w.h.send(direction)
        if w.blocked(chunk):
            print(f"FAULT blocked {direction}")
            return
        got = here()
        saved.append((direction, " ".join(got.split())[:180]))
        w.save(saved)
        print(f"{len(saved)} {direction} {state}", flush=True)
    print("FAULT sartorn street not reached")


if __name__ == "__main__":
    main()
