"""Show gold mentions in the latest inventory and container looks. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
# Latest inventory block
at = max(plain.rfind(">> 'i'"), plain.rfind(">> 'inv'"), plain.rfind(">> 'lcnt'"))
print("---RECENT INV/LCNT---")
print(plain[at:at + 1800])
print("---GOLD LINES AFTER LAST VAULT PUT---")
vault = plain.rfind("put three gold rings")
chunk = plain[vault:] if vault >= 0 else plain[-20000:]
for line in chunk.splitlines():
    if "gold" in line.lower():
        print(line)
