import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
plain = re.sub(r"39;49m", "", plain)
# last 25000 chars of recent hunt
tail = plain[-30000:]
# print command echoes and following room snippets
lines = tail.splitlines()
out = []
i = 0
while i < len(lines):
    line = lines[i]
    if line.startswith(">> "):
        chunk = [line]
        j = i + 1
        while j < len(lines) and not lines[j].startswith(">> ") and len(chunk) < 18:
            if lines[j].strip():
                chunk.append(lines[j][:160])
            j += 1
        blob = "\n".join(chunk)
        if "obvious exit" in blob.lower() or line.startswith(">> '"):
            out.append(blob)
            out.append("---")
        i = j
        continue
    i += 1
print("\n".join(out[-80:]))
