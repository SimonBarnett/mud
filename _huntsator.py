"""Retrace Upper Broadway from the Hubwards Gate to the Plaza of Broken Moons."""
import re

import disc_db
import hunt_loop as h

# Reverse of the walk out to the gate, then keep northwest toward the plaza.
BACKTRACK = [
    "northwest",
    "north",
    "northwest",
    "northwest",
    "northwest",
    "northwest",
    "northwest",
    "northwest",
]


def fresh(text: str) -> str:
    at = text.rfind(">> ")
    if at < 0:
        return text[-1800:]
    nl = text.find("\n", at)
    return text[nl + 1:] if nl >= 0 else text[-1800:]


def on_plaza(room: str) -> bool:
    body = " ".join(h.plain(room).lower().split())
    at = body.rfind("plaza of broken moons")
    if at < 0:
        return False
    pre = body[max(0, at - 30):at]
    return not any(word in pre for word in ("toward", "to the", "meets", "from the"))


def room_name(room: str) -> str:
    body = h.plain(room)
    at = body.lower().rfind("obvious exit")
    prose = body[:at] if at >= 0 else body
    for bit in re.split(r"(?<=[.])\s+", prose):
        clean = " ".join(bit.split())
        low = clean.lower()
        if len(clean) < 20 or low.startswith("it is a "):
            continue
        if "plaza of broken moons" in low and on_plaza(room):
            return "plaza of broken moons"
        if "hubwards gate" in low:
            return "Hubwards Gate"
        return clean[:140]
    return "unknown room"


def save_link(name: str, exits: dict) -> None:
    disc_db.ensure()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT location_id FROM dbo.location WHERE name = ?", name)
        row = cur.fetchone()
        if row:
            here = row[0]
        else:
            cur.execute(
                "INSERT INTO dbo.location (name, notes) OUTPUT INSERTED.location_id VALUES (?, ?)",
                name,
                "Walk back from the Hubwards Gate toward the Plaza of Broken Moons.",
            )
            here = cur.fetchone()[0]
        for direction, dest in exits.items():
            cur.execute(
                """
                MERGE dbo.location_exit AS t
                USING (SELECT ? AS from_location_id, ? AS direction) AS s
                ON t.from_location_id = s.from_location_id AND t.direction = s.direction
                WHEN MATCHED THEN UPDATE SET to_name = COALESCE(?, t.to_name), confirmed = 1
                WHEN NOT MATCHED THEN INSERT (from_location_id, direction, to_name)
                    VALUES (?, ?, ?);
                """,
                here, direction, dest or None, here, direction, dest or None,
            )
        con.commit()


def toward_plaza(room: str, found: list[str], back: str) -> str:
    forward = [step for step in found if step != back]
    body = " ".join(h.plain(room).lower().split())
    at = body.rfind("plaza of broken moons")
    if at >= 0:
        window = body[max(0, at - 50):at + 30]
        named = [step for step in forward if re.search(rf"\b{step}\b", window)]
        if len(named) == 1:
            return named[0]
    if "northwest" in forward:
        return "northwest"
    if len(forward) == 1:
        return forward[0]
    return ""


def main() -> None:
    previous = "Hubwards Gate"
    for index in range(16):
        if index < len(BACKTRACK):
            step = BACKTRACK[index]
        else:
            room = fresh(h.console())
            step = toward_plaza(room, h.exits_of(room), "")
        room = fresh(h.console())
        found = h.exits_of(room)
        if step not in found and found:
            # The planned reverse step is not printed. Use the plaza direction instead.
            step = toward_plaza(room, found, "")
        if step not in found:
            h.halt(f"missing {step} exits={found} at {room_name(room)}")
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        arrived = fresh(h.console())
        name = room_name(arrived)
        found = h.exits_of(arrived)
        save_link(previous, {step: name})
        save_link(name, {direction: "" for direction in found})
        h.status(f"saved {name} via {step} exits={found}")
        previous = name
        if on_plaza(arrived):
            h.status("at plaza of broken moons")
            return
    h.halt("plaza not reached")


if __name__ == "__main__":
    main()
