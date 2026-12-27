"""Fight lone fair targets, then take the one exit that is not the way back."""
import hunt_loop as h
from _circhunt import BACK, fresh_room
from _hop import fight
from _nw import blocked, sentence

ORDER = (
    "west", "northwest", "southwest", "north", "south",
    "northeast", "southeast", "east",
)


def main() -> None:
    came = "west"
    for _ in range(30):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        who = h.living_ids(room)
        print("LOOK", sentence(room), flush=True)
        print("WHO", ", ".join(who) if who else "-", flush=True)
        if who:
            fight(room)
            room = fresh_room()
        found = h.exits_of(room)
        back = BACK.get(came, "")
        forward = [
            d for d in ORDER
            if d in found and d != back and d not in ("up", "down") and not blocked(room, d)
        ]
        print("EXITS", " ".join(found), "back", back, flush=True)
        if len(forward) != 1:
            print("BRANCH", " ".join(forward), flush=True)
            return
        step = forward[0]
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        print("STEP", step, flush=True)
        came = step
    print("HALT long", flush=True)


if __name__ == "__main__":
    main()
