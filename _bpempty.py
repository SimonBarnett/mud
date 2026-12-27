"""Print backpack looks whose next line is not a contents line."""
import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
shown = 0
for match in re.finditer(r"two side pockets\.\nIt is open\.", text):
    start = max(0, match.start() - 180)
    print(text[start : match.end() + 40].replace("\n", " | "))
    print("---")
    shown += 1
    if shown >= 3:
        break
print("SHOWN", shown)
