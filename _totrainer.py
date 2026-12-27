"""Survey from the Shelox corner to Robert Hatchett. Record each room."""
import hunt_loop as h
import _survey as s

TAKEN = []


def room():
    text = h.latest_room(h.console())
    body = s.body_of(text).split("obvious exit")[-1]
    return body, h.exits_of(text)


def remember(name, direction):
    TAKEN.append((direction, name))
    try:
        import disc_db
        disc_db.save_route(
            "filigree-to-trainer",
            TAKEN,
            "From the Queen Shelox corner to Robert Hatchett in Palace Guard HQ.",
            "palace guard trainer",
            "Northwest at the northwestern extreme of Upper Broadway is the palace gate. Southwest from the gate is HQ.",
        )
    except Exception as exc:
        h.status(f"db {exc}")


def move(direction):
    if h.still_fighting(h.console()[-4000:]):
        h.halt("fighting")
    body, found = room()
    if direction not in found:
        h.halt(f"missing {direction} exits={found}")
    if s.forbidden(body, direction) and not (
        direction == "northwest" and "northwestern extreme" in body
    ):
        h.halt(f"forbidden {direction}")
    name = s.map_here(body, found, None)
    h.send(direction)
    remember(name, direction)
    h.status(f"path {direction} from {name}")


def main():
    body, found = room()
    if "shelox" not in body and "cured head" not in body:
        h.halt(f"not at shelox exits={found}")
    # Stop on the extreme, before the priest gate. The trainer order allows the gate.
    for direction in h.TO_TRAINER[:24]:
        move(direction)
        body, _found = room()
        if "northwestern extreme" in body:
            break
    body, found = room()
    if "northwestern extreme" not in body:
        h.halt(f"not at the gate exits={found}")
    if "northwest" not in found:
        h.halt(f"no gate exits={found}")
    move("northwest")
    body, found = room()
    if "southwest" not in found:
        h.halt(f"gate room exits={found}")
    move("southwest")
    body, _found = room()
    if "hatchett" not in body and "hatchett" not in h.plain(h.console()[-1500:]).lower():
        h.halt("hatchett not here")
    h.status("at trainer")


if __name__ == "__main__":
    main()
