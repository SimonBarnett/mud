"""Finish the current fight, then keep hunting. Weaker targets are killed."""
import hunt_loop as h

text = h.console()
if h.still_fighting(h.since_move(text)):
    h.wait_kill("sailor", h.since_move(text))
    h.sheathe_cutlasses()
    h.loot_corpse()

# The sailor room is the third east of the trainer walk. Two steps remain.
h.walk(h.TO_TRAINER[23:])
while True:
    if h.train() > 100000:
        print("STOP", flush=True)
        break
    h.walk(h.TO_SHOP)
    h.sell_pack()
    h.walk(h.TO_TRAINER)
