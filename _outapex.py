"""Leave the Apex Club hall back onto Esoteric Street."""
import hunt_loop as h


def here() -> str:
    text = h.plain(h.console())
    low = text.lower()
    cut = low.rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return " ".join(text.lower().split())


def go(direction: str, need: str) -> str:
    room = here()
    if direction not in h.exits_of(room):
        print(f"HALT {direction} not in {h.exits_of(room)}", flush=True)
        raise SystemExit(2)
    h.send(direction)
    room = here()
    if need not in room:
        print(f"HALT after {direction} {room[:180]}", flush=True)
        raise SystemExit(2)
    print(f"{direction} ok {h.exits_of(room)}", flush=True)
    return room


room = here()
if "main hall of the apex club" not in room:
    print(f"HALT not in the club hall {room[:180]}", flush=True)
    raise SystemExit(2)
go("west", "courtyard at the approximate centre")
go("north", "gravel path")
go("north", "esoteric street")
print("OUT", flush=True)
