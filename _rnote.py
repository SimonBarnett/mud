import disc_db

steps = [
    (direction, "")
    for direction in (
        "southeast", "west", "southwest", "southwest", "southwest", "west",
        "southwest", "west", "southwest", "west", "west", "southwest",
    )
]
disc_db.save_route(
    "lolinda-to-sartorn",
    steps,
    "Partial westbound Endless Street from Lolinda Lovelace. Stops on the three-room bend, short of Sartorn and Son.",
    "lolinda to sartorn",
    "12 steps from inside Lolinda. Last room: Endless curves east to the northeast and continues west (northeast, west). West from there circles three rooms. Sartorn is not on this prefix.",
)
print("saved", len(steps))
