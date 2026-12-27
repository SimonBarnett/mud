"""One step south onto Euphrasy from the Washer Way t-junction."""
import hunt_loop as h
from _circhunt import fresh_room


def main() -> None:
    room = fresh_room()
    found = h.exits_of(room)
    if "south" not in found:
        print(f"HALT south exits={found}", flush=True)
        return
    chunk = h.send("south")
    if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
        h.halt("blocked south")
    print("south", flush=True)
    print("HERE", " ".join(h.exits_of(fresh_room())), flush=True)


if __name__ == "__main__":
    main()
