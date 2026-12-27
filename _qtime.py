import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text)
hits = re.findall(r"It is a .{0,90}?(?:morning|afternoon|evening|night|day)", text)
print(hits[-1] if hits else "NONE")
