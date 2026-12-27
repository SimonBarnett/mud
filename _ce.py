"""Keep taking east. Hunt a lone fair target. Stop when east is not an exit."""
import hunt_loop as h
from _circhunt import fresh_room
from _hop import fight
from _nw import blocked, sentence

SKIP = ("mother", "granny", "brerand", "troll", "old woman", "old lady")


def main() -> None:
    for n in range(1, 26):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        who = h.living_ids(room)
        print("LOOK", sentence(room), flush=True)
        print("EXITS", " ".join(h.exits_of(room)), flush=True)
        print("WHO", ", ".join(who) if who else "-", flush=True)
        if who and not any(word in who[0].lower() for word in SKIP):
            fight(room)
            room = fresh_room()
        found = h.exits_of(room)
        if "east" not in found or blocked(room, "east"):
            print("STOP", flush=True)
            return
        chunk = h.send("east")
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt("blocked east")
        print("STEP", n, "east", flush=True)
    print("HALT long", flush=True)


if __name__ == "__main__":
    main()
