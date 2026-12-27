"""Scan the whole play console for hunt lessons. Read only."""
import re
from collections import Counter
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()
text = raw.decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
lines = text.splitlines()
print("lines", len(lines), "bytes", len(raw))

# Find the latest LONG hunt window: last resume marker is hard, so use last death and walk back to a login or hunt start.
# Scan the whole file for key events and print counts plus the last occurrence context.

patterns = {
    "heads_in": re.compile(r"heads in", re.I),
    "moves_aggressively": re.compile(r"moves aggressively", re.I),
    "arrives_from": re.compile(r"arrives? from", re.I),
    "you_kill": re.compile(r"^You kill ", re.I),
    "you_died": re.compile(r"corpse of Barleyfold", re.I),
    "disembodied": re.compile(r"disembodied spirit", re.I),
    "consider": re.compile(r"^>> 'consider ", re.I),
    "clubiai": re.compile(r"^>> 'clubiai ", re.I),
}
counts = Counter()
last = {}
for i, line in enumerate(lines):
    for name, pat in patterns.items():
        if pat.search(line):
            counts[name] += 1
            last[name] = i

print("counts", dict(counts))
print("last", last)

# Arrival phrases that are not "arrives from"
arrive_other = Counter()
for line in lines:
    low = line.lower().strip()
    if re.search(r"\b(heads in|moves aggressively|walks in|runs in|enters|charges in|rushes in)\b", low):
        arrive_other[low[:120]] += 1
print("\nOTHER ARRIVALS")
for phrase, n in arrive_other.most_common(40):
    print(n, phrase)

# Kills in the last hunt stretch: from last "LONG" isn't in console. Use last 200 kills.
kills = [ (i, lines[i].strip()) for i, line in enumerate(lines) if line.startswith("You kill ") ]
print("\nKILL COUNT", len(kills))
print("LAST 40 KILLS")
for i, line in kills[-40:]:
    print(i, line[:140])

# HP drops below 70 during the last death fight window
print("\nDEATH WINDOW HP")
death_at = last.get("you_died", len(lines) - 1)
for i in range(max(0, death_at - 250), min(len(lines), death_at + 5)):
    if lines[i].startswith("Hp:") or "heads in" in lines[i] or lines[i].startswith("You kill") or lines[i].startswith(">> "):
        print(i, lines[i][:160])
