"""Find recent gold-item mentions in container looks. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
for needle in (">> 'lcnt'", ">> 'l sa'", ">> 'look in satchel'", ">> 'look in backpack'", "gold "):
    at = plain.rfind(needle)
    print("LAST", needle, at)

at = plain.rfind(">> 'lcnt'")
print("---LCNT---")
print(plain[at:at + 2200] if at >= 0 else "none")
