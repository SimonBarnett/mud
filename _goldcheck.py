"""Show current gold items from the latest inventory and looks. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
at = max(plain.rfind(">> 'i'"), plain.rfind(">> 'inv'"), plain.rfind(">> 'lcnt'"))
print(plain[at:at + 1600])
print("---GOLD---")
for line in plain[at:].splitlines():
    if "gold" in line.lower() or "gtg" in line.lower():
        print(line)
