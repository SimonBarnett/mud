"""List non-Ankh-Morpork coin names seen in the play console."""
from pathlib import Path
import re
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
found = set()
for match in re.finditer(r"(?:Agatean Empire|Ephebian|Djelian|Klatchian|Omnian|Lancre)[A-Za-z' -]{0,40}", text):
    found.add(" ".join(match.group(0).split()).lower())
for name in sorted(found):
    if any(word in name for word in ("rhinu", "talent", "obol", "coin", "derech", "toon", "saveloy")):
        print(name)
print("---purse---")
at = text.lower().rfind("your purse contains")
print(" ".join(text[at:at+400].split()) if at >= 0 else "no purse")
