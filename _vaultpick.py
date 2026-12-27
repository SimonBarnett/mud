"""Check vault detection on saved vault rooms. Sends no MUD command."""
import re
from pathlib import Path

import daftjunk_minimap
import spectator as s

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
print("LIVE", repr(s.current_vault(text)))

def through(needle: str) -> str:
    at = plain.lower().rfind(needle)
    if at < 0:
        return ""
    end = plain.find("\n", at)
    return plain[: end + 1 if end >= 0 else at + len(needle)]

for name, needle in (
    ("nella", "large iron-lined room"),
    ("jonas", "cubby hole is here"),
):
    chunk = through(needle)
    block = daftjunk_minimap.room_block(chunk)
    print(name.upper(), repr(s.current_vault(chunk)))
    print(block[-280:])
    print("---")

genua = (
    "This is a square stone-lined chamber.  Steel lockers line the walls.\n"
    "There is one obvious exit: south.\n"
    "A steel locker is here.\n"
)
print("GENUA", repr(s.current_vault(genua)))
office = (
    "The owner of this office must have plenty of money to spare.\n"
    "There are two obvious exits: southwest and northeast.\n"
    "Jonas is standing here.\n"
)
print("OFFICE", repr(s.current_vault(office)))
