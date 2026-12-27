"""Follow the printed Zephire continuation and print the arrival."""
import sys

import hunt_loop as h


def here() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return " ".join(text.lower().split())


step = sys.argv[1]
room = here()
print("EXITS", h.exits_of(room), flush=True)
if step not in h.exits_of(room):
    print(f"HALT {step} not printed", flush=True)
    print(room[:300], flush=True)
    raise SystemExit(2)
h.send(step)
room = here()
print("AFTER", h.exits_of(room), flush=True)
print(room[:380], flush=True)
