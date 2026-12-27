import hunt_loop as h

crowd = """There are two obvious exits: east and west.
A poor beggar is standing here.
A travelling saleswoman is standing here.
A street lamp is emitting a grimy light here."""
guarded = """There are two obvious exits: east and west.
A poor beggar is standing here.
A watchman is standing here."""
pair = """There are two obvious exits: east and west.
A poor beggar and a travelling saleswoman are standing here."""
body = """There are two obvious exits: east and west.
A rich merchant is standing here.
A troll bodyguard is standing here."""
print("crowd", h.fight_candidates(crowd), repr(h.assist_risk(crowd, h.fight_candidates(crowd))))
print("pair", h.fight_candidates(pair), repr(h.assist_risk(pair, h.fight_candidates(pair))))
print("guarded", h.fight_candidates(guarded), h.assist_risk(guarded, h.fight_candidates(guarded)))
print("body", h.fight_candidates(body), h.assist_risk(body, h.fight_candidates(body)))
print("live", h.living_ids(crowd))
