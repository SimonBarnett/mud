import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
lines = plain.splitlines()
hits = [i for i, line in enumerate(lines) if "blood bay" in line.lower() or "dobin" in line.lower()]
print("hits", len(hits))
for i in hits[-8:]:
    start = max(0, i - 2)
    end = min(len(lines), i + 3)
    print("---", i)
    print("\n".join(lines[start:end]))
