"""Enter Mrs Green's shop from Zephire Street, sell, and leave north."""
import hunt_loop as h
import _circhunt as circ


def here() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return " ".join(text.lower().split())


room = here()
if "pohs dnah" not in room and "second" not in room:
    print(f"HALT not outside the shop {room[:180]}", flush=True)
    raise SystemExit(2)
if "south" not in h.exits_of(room):
    print(f"HALT south not in {h.exits_of(room)}", flush=True)
    raise SystemExit(2)
h.send("south")
room = here()
if "north" not in h.exits_of(room):
    print(f"HALT shop exits {h.exits_of(room)} {room[:180]}", flush=True)
    raise SystemExit(2)
circ.sell_loot()
print("SOLD", flush=True)
room = here()
if "north" not in room and "north" not in h.exits_of(room):
    h.send("look")
    room = here()
if "north" not in h.exits_of(room):
    print(f"HALT cannot leave {h.exits_of(room)}", flush=True)
    raise SystemExit(2)
h.send("north")
room = here()
print("STREET", h.exits_of(room), flush=True)
print(room[:240], flush=True)
