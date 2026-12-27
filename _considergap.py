import re
from pathlib import Path
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-200000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", raw)
# print last consider and following commands with nearby lines
lines = text.splitlines()
idxs = [i for i, line in enumerate(lines) if line.startswith(">> 'consider ") or line.startswith(">> 'clubiai ")]
for i in idxs[-12:]:
    print("---", i, lines[i])
    for j in range(i + 1, min(len(lines), i + 6)):
        print("   ", lines[j][:140])
