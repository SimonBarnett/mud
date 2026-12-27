"""List distinct coin phrases seen in the play console."""
from pathlib import Path
import re
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
found = set()
for match in re.finditer(
    r"(?:Ankh-Morpork|Agatean Empire|Ephebian|Djelian|Klatchian|Omnian|Lancre|Genuan|Uberwald)[A-Za-z' -]{0,30}",
    text,
):
    phrase = " ".join(match.group(0).split()).lower().rstrip(" .,")
    if any(word in phrase for word in (
        "dollar", "pence", "penny", "rhinu", "talent", "obol", "derech", "toon", "coin", "royal",
    )):
        found.add(phrase)
for name in sorted(found):
    print(name)
