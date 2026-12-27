"""Find oats, sacks, and the latest room/inventory. Sends no commands."""
import re
import time
from pathlib import Path

cmds = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("CMDS_TAIL")
print("\n".join(cmds[-20:]))
print("CMDS_MTIME", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\cmds.txt").stat().st_mtime)))

# recent cmds mentioning oats, sack, hole, feed
print("RECENT_CMDS_MATCH")
for i, line in enumerate(cmds[-400:], start=max(1, len(cmds) - 399)):
    low = line.lower()
    if any(w in low for w in ("oat", "sack", "feed", "hole", "hay", "apple")):
        print(f"{i}: {line}")

raw = Path(r"C:\mud\play-console.txt").read_bytes()
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw.decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# search last 200k chars for oats as a word
tail = plain[-250000:]
print("OATS_HITS_IN_TAIL")
for m in re.finditer(r".{0,80}\boats\b.{0,80}", tail, re.I):
    print(m.group(0).replace("\n", " | "))

print("SACK_HITS")
hits = list(re.finditer(r".{0,60}burlap sack.{0,80}", tail, re.I))
for m in hits[-8:]:
    print(m.group(0).replace("\n", " | "))

print("CONSOLE_TAIL")
print(plain[-2200:])
print("NOW", time.strftime("%H:%M:%S"))
print("CON_MTIME", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\play-console.txt").stat().st_mtime)))
