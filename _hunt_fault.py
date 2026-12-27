import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# find last hunt-related echoes
for needle in (">> 'southwest'", ">> 'south'", ">> 'look'", "clever thief", "FAULT"):
    print(needle, plain.rfind(needle))

idx = plain.rfind(">> 'southwest'")
print("---FROM LAST SOUTHWEST---")
print(plain[idx:idx+2200])
print("---TAIL---")
print(plain[-800:])
