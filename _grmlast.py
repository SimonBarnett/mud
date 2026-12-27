"""Show the latest assess and groom sequence. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
for needle in (">> 'assess dobin needs'", ">> 'groom dobin'", ">> 'ldb'", ">> 'check dobin saddlebags'"):
    at = plain.rfind(needle)
    print("===", needle, at)
    if at >= 0:
        print(plain[at:at + 700])
        print()
