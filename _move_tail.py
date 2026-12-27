import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_bytes()[-8000:].decode("utf-8", "replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
lines = plain.splitlines()
print("--- command echoes ---")
for line in lines:
    if line.startswith(">>"):
        print(line)
print("--- last room ---")
print("\n".join(lines[-25:]))
print("--- mapgo ---")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
