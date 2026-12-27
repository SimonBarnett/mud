"""See whether the resumed hunt attacked the blood bay horse."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-250000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
# start at the resume look/route
mark = plain.rfind("ROUTE")  # not in console
idx = plain.rfind(">> 'east'\nYou move across the uneven cobbles to another part of Sator Square.\n         |/ This is the northern edge")
if idx < 0:
    idx = plain.rfind("northern edge of Sator Square.  All around")
chunk = plain[idx:] if idx >= 0 else plain[-40000:]
print("chunk start", idx, "len", len(chunk))
keys = (
    "horse",
    "dobin",
    "clubiai",
    "consider",
    "you kill",
    "attacks you",
    "ghost of a blood bay",
)
for line in chunk.splitlines():
    low = line.lower()
    if any(k in low for k in keys) or line.startswith(">> "):
        print(line[:200])
print("--- mapgo ---")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
