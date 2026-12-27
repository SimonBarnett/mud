"""List commands during later vault visits after the last gtg put. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
at = plain.rfind("You put three gold rings and the gold hoop earring")
chunk = plain[at:]
# Print command echoes and gold/drawer lines after the put.
for line in chunk.splitlines():
    low = line.lower()
    if line.startswith(">> ") or "gold" in low or "drawer" in low or "iron-lined" in low:
        print(line)
