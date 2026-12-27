"""Follow the single forward exit. Stop at a junction, a repeat, or a landmark."""
import re
import disc_db
import hunt_loop as h

BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "northwest": "southeast",
    "southeast": "northwest", "southwest": "northeast",
    "up": "down", "down": "up",
}
STOP = ("broadway", "the maul", "filigree", "mended drum", "palace", "small gods", "brass bridge", "maudlin", "shelox", "unseen university")
seen = set()


def room_text(blob: str) -> str:
    plain = h.plain(blob)
    at = plain.lower().rfind("obvious exit")
    if at < 0:
        return plain[-800:]
    start = plain.rfind(">>", 0, at)
    return plain[start if start >= 0 else 0:at + 180]


def sentence(room: str) -> str:
    text = h.plain(room)
    text = re.sub(r"\s+", " ", text)
    # Drop the command echo.
    text = re.sub(r">> '.*?'", " ", text)
    low = text.lower()
    at = low.rfind("it is ")
    # Prefer the sentence that names the street.
    for key in ("this is", "this part", "phedre", "king's", "just to", "shops of"):
        i = low.find(key)
        if i >= 0:
            bit = text[i:i + 160]
            return re.split(r"(?<=[.!])\s", bit)[0][:140]
    return text[:140]


def main() -> None:
    prev = "Phedre Road curves southwest"
    back = "west"
    for n in range(8):
        room = h.latest_room(h.console())
        exits = h.exits_of(room)
        name = sentence(room)
        key = name[:80]
        if key in seen:
            print("REPEAT", name)
            return
        seen.add(key)
        disc_db.save_place(name, {d: "" for d in exits}, [], name)
        if prev and back:
            # link is best-effort; name may be a sentence
            pass
        low = h.plain(room).lower()
        if any(word in low for word in STOP):
            print("LANDMARK", name)
            print("EXITS", exits)
            return
        ids = h.living_ids(room)
        if ids:
            h.fight_room(room)
            room = h.latest_room(h.console())
            exits = h.exits_of(room)
        forward = [step for step in exits if step != back]
        print(f"{n} {name} exits={exits} forward={forward}")
        if len(forward) != 1:
            print("STOP junction")
            return
        step = forward[0]
        chunk = h.send(step)
        if "can't go" in chunk.lower() or "cannot go" in chunk.lower() or "is locked" in chunk.lower():
            print("BLOCKED", step)
            return
        back = BACK.get(step, "")
        prev = name
    print("LIMIT")


if __name__ == "__main__":
    main()
