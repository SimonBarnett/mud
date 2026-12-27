import re
from pathlib import Path
import hunt_loop as h
import spectator
import importlib.util

spec = importlib.util.spec_from_file_location("qfil", r"C:\mud\_qfil.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)

cases = {
    "directional": """>> 'look'
There are two obvious exits: north and southeast.
A junior postman is standing here.
A good-looking captain is standing here.
The junior postman leaves southeast.
""",
    "moves and leaves place": """>> 'look'
There are two obvious exits: north and southeast.
A junior postman is standing here.
A junior postman moves and leaves the Plaza of Broken Moons.
""",
    "moves direction and leaves place": """>> 'look'
There are two obvious exits: north and southeast.
Tneduts is standing here.
Tneduts moves west and leaves Peasant Parade.
""",
    "wrapped group": """>> 'look'
There are two obvious exits: north and southeast.
A vague banker is standing here and a troll bodyguard is standing here.
A vague banker and a troll bodyguard move north and leave the Plaza of Broken
     Moons.
""",
    "plural group directional": """>> 'look'
There are two obvious exits: north and southeast.
Obscure Plugh is standing here.
Obscure Plugh and the greyish cloud leave northwest.
""",
    "stall": """>> 'look'
There are two obvious exits: north and southeast.
A rugged warrior is standing here.
A rugged warrior leaves a stall onto the Maul.
""",
    "backward": """>> 'look'
There are two obvious exits: north and southeast.
A scarred man is standing here.
The scarred man leaves backward.
""",
    "two leave": """>> 'look'
There are two obvious exits: north and southeast.
Two bodyguards are standing here.
Two bodyguards leave north.
""",
    "still here": """>> 'look'
There are two obvious exits: north and southeast.
A junior postman is standing here.
A good-looking captain arrives from the north.
""",
    "prose": """>> 'look'
There are two obvious exits: north and southeast.
A junior postman is standing here.
The noise of Peasant Parade falls behind you as you leave the area.
Ancient Haplo recovers the corpse of a priest and leaves it here.
""",
}
for label, text in cases.items():
    print(f"{label}: spectator={spectator.room_people(text)} area={q.living_in_room(text)}")

plain = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
unmatched = {}
for line in spectator.event_lines(plain.splitlines()):
    stripped = re.sub(r"^>\s*", "", line.strip())
    if re.search(r"\b(?:leaves?|leave)\b", stripped, re.I) and re.search(
        r"\b(?:north|south|east|west|northeast|northwest|southeast|southwest|backward|stall)\b",
        stripped,
        re.I,
    ):
        if spectator.departure_names(stripped) is None:
            unmatched[stripped] = unmatched.get(stripped, 0) + 1
print("unmatched departure-like lines:")
for line, n in sorted(unmatched.items(), key=lambda kv: -kv[1])[:25]:
    print(n, line[:180])
print("live source people:", spectator.room_people(plain))
