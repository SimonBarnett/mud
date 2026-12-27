"""Print container looks made in the vault after gold was stored. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
at = plain.rfind("You put three gold rings and the gold hoop earring")
chunk = plain[at:]
for cmd in (">> 'look in backpack'", ">> 'look satchel'", ">> 'look pouch'", ">> 'inv'"):
    start = 0
    n = 0
    while n < 4:
        found = chunk.find(cmd, start)
        if found < 0:
            break
        print(chunk[found:found + 700])
        print("====")
        start = found + len(cmd)
        n += 1
