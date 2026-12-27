"""Print recent vault-room looks from the console. Sends no MUD command."""
import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
needles = (
    "iron-lined room",
    "cubby hole is here",
    "steel locker",
    "octiron",
    "strongroom",
    "safety deposit",
)
for needle in needles:
    at = plain.lower().rfind(needle)
    print("===", needle, at)
    if at >= 0:
        start = plain.rfind("\n", 0, max(0, at - 400))
        print(plain[start:at + 500])
        print()
