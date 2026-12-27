"""Leave the old woman's room. Do not attack. Do not sheathe."""
import hunt_loop as h

h.send("look")
found = h.exits_of(h.latest_room(h.console()))
for direction in ("north", "west", "south", "east", "northeast", "northwest", "southwest", "southeast"):
    if direction in found:
        h.send(direction)
        print(f"LEFT {direction} exits={found}", flush=True)
        break
else:
    print(f"FAULT no exit {found}", flush=True)
