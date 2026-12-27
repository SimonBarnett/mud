import spectator
import hunt_loop as h
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = h.plain(text)
at = plain.lower().rfind("obvious exit")
print(plain[at:at+2500])
print("--- people", spectator.room_people(text))

line = "The dreamy banker, the troll bodyguard and two bodyguards leave northwest."
print("departure names", spectator.departure_names(line))

room = """>> 'look'
There are three obvious exits: northwest, southeast and west.
An accountant is standing here.
A dreamy banker, a troll bodyguard and two bodyguards arrive from the
northwest.
The dreamy banker, the troll bodyguard and two bodyguards leave northwest.
"""
print("synthetic", spectator.room_people(room))
for name in ["two bodyguards", "bodyguards", "dreamy banker"]:
    print(repr(name), "kept as", repr(spectator.keep_person(name)))
print(h.beings("""There are three obvious exits: northwest, southeast and west.
Two bodyguards are standing here.
"""))
