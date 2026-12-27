"""Finish the short route into the vault, then return without Widdershins."""
import hunt_loop as h


def show(cmd: str) -> str:
    text = h.plain(h.send(cmd, timeout=25))
    print("CMD", cmd)
    for line in text.splitlines():
        flat = " ".join(line.split())
        low = flat.lower()
        if any(key in low for key in ("obvious exit", "iron-lined", "robert hatchett", "wooden hatch", "nella")):
            print(flat[:180])
    return text


show("down")
show("north")
show("look")
for direction in ("south", "up", "southwest", "south", "southwest", "southwest", "northwest", "southwest"):
    show(direction)
show("look")
print("DONE route")
