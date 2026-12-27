import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()
text = re.sub(r"\x1b\[[0-9;]*m", "", raw.decode("utf-8", "replace"))
lines = text.splitlines()
echoes = [i for i, line in enumerate(lines) if line.startswith(">>")]
print("echo count", len(echoes))
for i in echoes[-12:]:
    print(i, lines[i])
print("--- after last echo ---")
if echoes:
    print("\n".join(lines[echoes[-1]:echoes[-1] + 20]))
print("--- last exits ---")
for i, line in enumerate(lines):
    if "obvious exit" in line.lower():
        last = i
print("\n".join(lines[last - 8:last + 6]))
print("console lines", len(lines))
