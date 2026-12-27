import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# collapse for phrase search
flat = re.sub(r"\s+", " ", plain)

for phrase in (
    "The blood bay horse begins to follow you.",
    "begins to follow",
    "starts to follow",
    "is following you",
    "stops following",
    "bored of following",
):
    print(phrase, flat.lower().count(phrase.lower()))

idx = plain.find("The blood bay horse begins to follow you.")
print("---SUCCESS CONTEXT---")
print(plain[max(0, idx-800):idx+400])

# last 15 lead outcomes, whitespace collapsed per reply
print("---RECENT LEADS---")
parts = plain.split(">> 'lead dobin'")
for part in parts[-12:]:
    blob = re.sub(r"\s+", " ", part)[:220]
    print(blob)
    print("---")

# latest score / riding if present
for needle in ("guild points", "riding.horse", "Horse riding", "adventuring.movement.riding"):
    i = plain.lower().rfind(needle.lower())
    print("NEEDLE", needle, i)
    if i >= 0:
        print(re.sub(r"\s+", " ", plain[max(0, i-80):i+120]))
