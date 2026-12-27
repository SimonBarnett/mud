"""See vault visits and gold handling after the last gtg drawer put. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
at = plain.rfind("You put three gold rings and the gold hoop earring")
print("PUT", at)
chunk = plain[at:] if at >= 0 else ""
for needle in ("iron-lined", "get gtg", "put gtg", "gold things", "gold ring", "gold necklace", "vault_chores", ">> 'north'"):
    print(needle, chunk.lower().count(needle.lower()) if needle != ">> 'north'" else chunk.count(needle))
print("---VAULT ROOMS AFTER PUT---")
idx = 0
while True:
    found = chunk.find("iron-lined", idx)
    if found < 0:
        break
    print(chunk[max(0, found - 80):found + 120].replace("\n", " | "))
    print("---")
    idx = found + 10
print("---CMDS TAIL---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-30:]))
