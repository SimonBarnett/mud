import hunt_loop

text = hunt_loop.console()
if hunt_loop.still_fighting(text[-4000:]):
    hunt_loop.wait_kill("woman", text[-800:])
    hunt_loop.sheathe_cutlasses()
    hunt_loop.loot_corpse()
print("SPUN")
