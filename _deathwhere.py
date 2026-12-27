import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()
# last 400k is enough for this death
text = raw[-400000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
keys = (
    "you die",
    "you are dead",
    "corpse of barleyfold",
    "disembodied",
    "priest",
    "priestess",
    "kill the",
    "you killed",
)
lines = text.splitlines()
hits = []
for i, line in enumerate(lines):
    low = line.lower()
    if any(k in low for k in keys):
        hits.append(i)
print("hits", len(hits), "lines", len(lines))
for i in hits[-40:]:
    start = max(0, i - 1)
    end = min(len(lines), i + 2)
    print("---", i)
    for j in range(start, end):
        print(lines[j][:180])
