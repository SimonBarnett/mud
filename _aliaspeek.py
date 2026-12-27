"""Show the latest sellbp and loot alias lines. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
for needle in (">> 'alias sellbp'", ">> 'alias loot'", ">> 'alias sta'", ">> 'alias pib'", ">> 'alias stats'", ">> 'alias sharpen'", ">> 'alias sh'"):
    at = plain.rfind(needle)
    print("===", needle, at)
    if at >= 0:
        print(plain[at : at + 420])
        print()
