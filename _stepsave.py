"""Move one printed exit, then save the room. Usage: python _stepsave.py east"""
import re
import sys
import disc_db
import hunt_loop as h

BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "northwest": "southeast",
    "southeast": "northwest", "southwest": "northeast",
    "up": "down", "down": "up",
}


def title_of(room: str):
    text = h.plain(room)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith(">")]
    body = []
    for ln in lines:
        if re.match(r"^[\+\*\|\\\-\s@]+$", ln):
            continue
        if ln.lower().startswith("there are") or ln.lower().startswith("it is ") or "obvious exit" in ln.lower():
            break
        body.append(ln)
    desc = " ".join(body)
    desc = re.sub(r"\s+", " ", desc).strip()
    low = desc.lower()
    if "rest of the watch house" in low and "flint" in low:
        return "Pseudopolis Yard booking room", desc
    if "western end of the corridor" in low:
        return "Watch House cellar, west end", desc
    if "pseudopolis yard" in low and "watch house" not in low:
        return "Pseudopolis Yard", desc
    if "mended drum" in low:
        return "Outside the Mended Drum", desc
    # A short stable name from the first sentence.
    sentence = re.split(r"(?<=[.!])\s", desc, maxsplit=1)[0]
    name = sentence[:180] if sentence else "unnamed room"
    return name, desc


def npcs(room: str):
    found = []
    for match in re.finditer(
        r"((?:A|An|The) [^.\n]{2,80}?) (?:is|are) (?:standing|sitting|lying|here)",
        h.plain(room),
    ):
        found.append((match.group(1).strip(), "npc"))
    return found


def persist(room: str, came: str, step: str, force: str = "") -> None:
    exits = h.exits_of(room)
    name, desc = title_of(room)
    if force:
        name = force
    disc_db.save_place(name, {d: "" for d in exits}, npcs(room), desc[:900])
    if came and step and step != "save":
        with disc_db.connect() as con:
            cur = con.cursor()
            cur.execute("SELECT location_id FROM dbo.location WHERE name = ?", came)
            row = cur.fetchone()
            if row:
                cur.execute(
                    """
                    MERGE dbo.location_exit AS t
                    USING (SELECT ? AS from_location_id, ? AS direction) AS s
                    ON t.from_location_id = s.from_location_id AND t.direction = s.direction
                    WHEN MATCHED THEN UPDATE SET to_name = ?, confirmed = 1
                    WHEN NOT MATCHED THEN INSERT (from_location_id, direction, to_name)
                        VALUES (?, ?, ?);
                    """,
                    row[0], step, name, row[0], step, name,
                )
                con.commit()
    print("NAME:", name)
    print("EXITS:", ", ".join(exits))
    print(desc[:400])
    return name


def main() -> None:
    step = sys.argv[1]
    came = sys.argv[2] if len(sys.argv) > 2 else ""
    if step == "save":
        persist(h.latest_room(h.console()), came, step, sys.argv[3] if len(sys.argv) > 3 else "")
        return
    chunk = h.send(step)
    low = chunk.lower()
    if "the door is locked" in low or "can't go" in low or "cannot go" in low:
        print("BLOCKED")
        print(chunk[-400:])
        return
    persist(h.latest_room(h.console()), came, step, sys.argv[3] if len(sys.argv) > 3 else "")


if __name__ == "__main__":
    main()
