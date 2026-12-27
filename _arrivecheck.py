"""Check group and wrapped arrivals. Sends no game command."""
from pathlib import Path

import spectator

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
print("now", spectator.room_people(text))

crew = (
    "There are three obvious exits: up, south and north.\n"
    "Coffin Henry, Arnold Sideways, the Duck Man, Foul Ole Ron and Ron's terrier\n"
    "arrive from the south.\n"
)
print("crew arrive", spectator.room_people(crew))
print(
    "crew leave",
    spectator.room_people(
        crew
        + "> Coffin Henry, Arnold Sideways, the Duck Man, Foul Ole Ron and Ron's terrier\n"
        + "leave up.\n"
    ),
)

haplo = (
    "There are two obvious exits: north and south.\n"
    "Ancient Haplo and a bright red cloud arrive from the south.\n"
)
print("haplo arrive", spectator.room_people(haplo))
print(
    "haplo leave",
    spectator.room_people(haplo + "Ancient Haplo and the bright red cloud leave north.\n"),
)

goat = (
    "There are two obvious exits: east and west.\n"
    "Treacherous Pedro Daluka and a temperamental black and white goat arrive from\n"
    "the east.\n"
)
print("goat arrive", spectator.room_people(goat))

paper = (
    "There are two obvious exits: north and south.\n"
    "A drunken sailor is standing here.\n"
    "A paperboy arrives from the southeast.\n"
    "> The paperboy leaves north.\n"
)
print("paperboy", spectator.room_people(paper))

alone = (
    "There are two obvious exits: north and south.\n"
    "Akira arrives from the west.\n"
)
print("player", spectator.room_people(alone))

stay = (
    "There is one obvious exit: north.\n"
    "Ancient Haplo is standing here.\n"
    "> Ancient Haplo recovers the corpse of the splatter and leaves it here.\n"
)
print("haplo stays", spectator.room_people(stay))
