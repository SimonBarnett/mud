"""West, then the one exit that is not the way back. Stop at a branch or a gate."""
import hunt_loop as h
from _circhunt import BACK, fresh_room
from _hop import body, fight
from _westend import skip

WESTISH = ("west", "southwest", "northwest", "south", "north", "southeast", "northeast", "east")


def sentence(room: str) -> str:
    text = body(room)
    for part in text.split("."):
        if any(word in part.lower() for word in ("street", "gate", "junction")):
            return " ".join(part.split())[:200]
    return " ".join(text.split())[:200]


def at_gate(room: str) -> bool:
    low = body(room).lower()
    return "you are at the" in low and "gate" in low


def main() -> None:
    came = "northwest"
    forced = "west"
    for _ in range(30):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        if "sartorn" not in room.lower() and not forced:
            fight(room)
            room = fresh_room()
        if at_gate(room):
            print("GATE", sentence(room), flush=True)
            print("EXITS", " ".join(h.exits_of(room)), flush=True)
            return
        found = h.exits_of(room)
        back = BACK.get(came, "")
        print("LOOK", sentence(room), flush=True)
        print("EXITS", " ".join(found), "back", back, flush=True)
        if forced and forced in found:
            step = forced
            forced = ""
        else:
            forward = [
                d for d in WESTISH
                if d in found and d != back and d not in ("up", "down") and not skip(room, d)
            ]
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
