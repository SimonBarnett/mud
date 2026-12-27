import re
from pathlib import Path
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-80000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", raw)
for key in ("sabre", "club", "scabbard", "belt loop", "waterskin"):
    print(key, text.lower().rfind(key))
# print last mentions
lines = text.splitlines()
for i, line in enumerate(lines):
    low = line.lower()
    if "sabre" in low or "club" in low or "scabbard" in low:
        print(i, line.strip()[:160])
