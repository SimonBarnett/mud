"""Print satchel and backpack sections from the latest lcnt. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
at = plain.rfind(">> 'lcnt'")
chunk = plain[at:at + 5000]
print(chunk)
