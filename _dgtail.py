"""Show the dgroom run, especially hay and towel steps. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
at = plain.rfind(">> 'dgroom'")
print(plain[at:at + 4500] if at >= 0 else "missing")
