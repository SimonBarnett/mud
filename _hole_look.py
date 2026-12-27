import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'l hole'")
print("LHOLE_IDX", idx)
if idx >= 0:
    print(plain[idx:idx+1800])
print("---BACKPACK LAST---")
for needle in (">> 'l bp'", ">> 'look in backpack'", ">> 'l containers'", ">> 'i'"):
    i = plain.rfind(needle)
    print(needle, i)
