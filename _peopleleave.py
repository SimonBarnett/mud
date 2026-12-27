"""Replay people add/remove after the latest exits. Sends no game command."""
from pathlib import Path
import re

import hunt_loop
import spectator

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text)
at = plain.lower().rfind("obvious exit")
start = plain.rfind("\n", 0, at)
room = plain[start + 1 :]
print("exit snippet", repr(plain[at:at + 80]))
counts = {}

def show(label, name):
    cleaned = spectator.keep_person(name)
    print(label, repr(name), "->", repr(cleaned), "counts", dict(counts))

for name in hunt_loop.beings(room):
    cleaned = spectator.keep_person(name)
    counts[cleaned.lower()] = counts.get(cleaned.lower(), 0) + 1
    show("being", name)

for line in plain[at:].splitlines()[1:]:
    stripped = line.strip()
    arrived = re.match(r"^(.+?)\s+arrives from\b", stripped, re.I)
    if arrived:
        cleaned = spectator.keep_person(arrived.group(1))
        if cleaned:
            counts[cleaned.lower()] = counts.get(cleaned.lower(), 0) + 1
        show("arrive", arrived.group(1))
        continue
    killed = re.match(r"^You kill (?:the |a |an )?(.+?)\.?$", stripped, re.I)
    if killed:
        cleaned = spectator.keep_person(killed.group(1))
        if cleaned and counts.get(cleaned.lower()):
            counts[cleaned.lower()] -= 1
        show("kill", killed.group(1))
        continue
    left = re.match(
        r"^(?:The |A |An )?(.+?)\s+(?:moves\s+\S+\s+and )?leaves\s+(?:north|south|east|west|northeast|northwest|southeast|southwest|up|down|in|out)\b",
        stripped,
        re.I,
    )
    if left:
        cleaned = spectator.keep_person(left.group(1))
        before = counts.get(cleaned.lower(), 0) if cleaned else 0
        if cleaned and counts.get(cleaned.lower()):
            counts[cleaned.lower()] -= 1
        show("leave", left.group(1))
        print("  before", before)
