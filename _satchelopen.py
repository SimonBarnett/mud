"""Print the open satchel look from the vault visit. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
at = plain.rfind("You put three gold rings and the gold hoop earring")
chunk = plain[at:]
found = chunk.find(">> 'look satchel'")
# last look satchel in that vault stay
while True:
    nxt = chunk.find(">> 'look satchel'", found + 1)
    if nxt < 0:
        break
    found = nxt
print(chunk[found:found + 900])
print("---BACKPACK---")
b = chunk.rfind(">> 'look in backpack'")
print(chunk[b:b + 700])
