import hunt_loop as h

chunk = h.console()[-2000:]
if not h.still_fighting(chunk):
    print("NOT FIGHTING")
    raise SystemExit(0)
print("specials")
done = h.wait_kill("paperboy", chunk)
h.sheathe_cutlasses()
if "you kill" in done.lower():
    h.loot_corpse()
print("DONE")
