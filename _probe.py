"""Northwest into the secluded part of the Barbican Plaza. Record it."""
import hunt_loop as h
import _survey as s


def body_found():
    room = h.latest_room(h.console())
    body = s.body_of(room).split("obvious exit")[-1]
    return body, h.exits_of(room)


def main() -> None:
    if h.act_here() == "left":
        h.halt("one exit")
    body, found = body_found()
    if "northwest" not in found or "secluded part of the plaza" not in body:
        h.halt(f"not the plaza mouth exits={found}")
    here = s.map_here(body, found, ("opens out into the barbican plaza", "west"))
    h.send("northwest")
    h.act_here()
    body, found = body_found()
    name = s.map_here(body, found, (here, "northwest"))
    h.status(f"saw {name} exits={found}")
    low = h.plain(h.console()[-2500:]).lower()
    if "hatch" in body or "hatch" in low:
        chunk = h.send("look hatch")
        h.status("hatch " + " ".join(h.plain(chunk).split())[-400:])
    if "vault" in body or "vault" in h.plain(h.console()[-2500:]).lower():
        h.status("FOUND")
        return
    h.status("recorded")


if __name__ == "__main__":
    main()
