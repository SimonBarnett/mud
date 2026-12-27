import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'west'")
# first west of the lanfear walk is earlier; find the walk start look
start = plain.rfind("blackened piece")
# better: last look before the walk
start = plain.rfind("START")  # not in console
start = plain.rfind(">> 'look'")
# find the look that saw the crater just before STEP walk: the look immediately before first west of this trip
# Use last occurrence of the crater look that includes afternoon
mark = plain.rfind("secundus summer's afternoon")
print("MARK", mark)
chunk = plain[mark:]
flat = re.sub(r"\s+", " ", chunk)
for phrase in ("forgotten", "blood bay", "follows", "following", "Lanfear"):
    print(phrase, flat.lower().count(phrase.lower()))
print("---HORSE LINES---")
for line in chunk.splitlines():
    low = line.lower()
    if "horse" in low or "forgotten" in low or "follow" in low or "lanfear" in low:
        print(line)
