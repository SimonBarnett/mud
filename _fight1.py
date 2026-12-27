import hunt_loop as h
room = h.latest_room(h.console())
print("IDS", h.living_ids(room))
h.fight_room(room)
print("DONE")
print(h.console()[-600:])
