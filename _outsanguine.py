"""Leave Sanguine Asphyxia's shop back onto Lobbin Clout."""
import hunt_loop as h


def here() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return " ".join(text.lower().split())


room = here()
if "shop is unusually dark" not in room:
    print("HALT not in the dark shop", flush=True)
    raise SystemExit(2)
if "south" not in h.exits_of(room):
    print(f"HALT south not in {h.exits_of(room)}", flush=True)
    raise SystemExit(2)
h.send("south")
room = here()
if "lobbin clout" not in room or "black-painted shop" not in room:
    print(f"HALT not back on lobbin {room[:180]}", flush=True)
    raise SystemExit(2)
print("OUT", h.exits_of(room), flush=True)
