import re
from pathlib import Path

text = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"D:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
at = text.rfind("Coffee Tables")
chunk = text[at:]
dirs = {"northeast", "northwest", "southeast", "southwest", "north", "south", "east", "west"}
for match in re.finditer(r">> '([^']+)'", chunk):
    cmd = match.group(1)
    if cmd.split()[0] not in dirs:
        continue
    after = chunk[match.end(): match.end() + 1200]
    exits = re.search(r"There (?:is|are).*?obvious exits?: ([^\n]+)", after)
    title = re.search(r"(Park Lane|Salis Street|Hidden Corner|Hide Park|Prouts|Long Wall|Coffee Tables)[^\n]{0,70}", after)
    print(cmd, "|", (title.group(0)[:75] if title else "?"), "|", (exits.group(1)[:90] if exits else "no exits"))
