"""Print recent backpack looks and the latest loot alias."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
low = text.lower()
for marker in ("look in backpack", "l bp", "look bp"):
    at = low.rfind(marker)
    print("MARKER", marker, at)
    if at >= 0:
        print(text[at:at + 1800])
        print("---")
at = low.rfind("alias loot")
print("ALIAS", at)
if at >= 0:
    print(text[at:at + 600])
at = low.rfind("nickname trashloot")
print("NICK", at)
if at >= 0:
    print(text[at:at + 400])
print("too heavy", low.count("too heavy to put in a pocket"))
