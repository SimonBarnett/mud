"""List coin place-names seen in the console."""
from pathlib import Path
import re
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")).lower()
places = set()
for match in re.finditer(r"([a-z][a-z' -]{2,30})\s+(?:dollars?|pence|penny|rhinus?|talents?|oboli|obolus|derechmi|derechmus|tooni|toon|farthings?|sixpence|tuppence|thruppence|ha'penny|royals?|crowns?|guilders?)", text):
    places.add(" ".join(match.group(0).split()))
for name in sorted(places):
    print(name)
