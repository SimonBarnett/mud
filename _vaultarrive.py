"""Print room text just before an old vault arrival."""
import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
at = text.lower().rfind("large iron-lined room")
print("AT", at)
chunk = text[max(0, at - 6000) : at]
# keep command echoes and short room lines
for line in chunk.splitlines():
    flat = " ".join(line.split())
    if flat.startswith(">>") or flat.startswith("There are") or flat.startswith("There is") or "Barbican" in flat or "secluded" in flat.lower() or "nestled" in flat.lower() or "Small Gods" in flat:
        print(flat[:180])
