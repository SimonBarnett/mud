"""Hunt from Palace Guard HQ entrance to the Filigree general store."""
import hunt_loop as h

# Reverse of saved filigree-to-trainer. Last south is the shop door.
STREET = [
    "northeast",
    "southeast",
    "southwest",
    "west",
    "west",
    "west",
    "northwest",
    "northwest",
    "north",
    "northwest",
    "north",
    "northwest",
    "northeast",
    "northeast",
    "northeast",
    "east",
    "east",
    "west",
    "west",
    "west",
    "southwest",
    "southwest",
    "west",
    "southwest",
    "west",
    "west",
]


def main() -> None:
    h.walk(STREET)
    room = h.latest_room(h.console())
    found = h.exits_of(room)
    if "south" not in found:
        h.halt(f"no south into the store exits={found}")
    h.send("south")
    h.send("look")
    h.status("at general store")


if __name__ == "__main__":
    main()
