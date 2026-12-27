import disc_db
disc_db.save_place(
    "Mended Drum main bar",
    {"up": "", "north": "", "south": "", "west": ""},
    [
        ("helpful street urchin", "npc"),
        ("Hibiscus Dunelm", "npc"),
        ("Green Slab box", "fixture"),
        ("AM Daily box", "fixture"),
        ("Hogswatch Tree", "fixture"),
        ("peanut tray", "fixture"),
        ("dart board", "fixture"),
        ("almost rotten pumpkin", "floor"),
        ("drab red robe", "floor"),
    ],
    "Main bar of the Mended Drum. Bar along the northeast, shelves of drinks east of it. Exits up, north, south, west. Godmother raised Barleyfold here. Do not fight the urchin.",
)
print("saved")
