from pathlib import Path
import re

def tail_text(path, n):
    with open(path, "rb") as f:
        f.seek(0, 2)
        size = f.tell()
        f.seek(max(0, size - n))
        data = f.read()
    text = data.decode("utf-8", "replace")
    return re.sub(r"\x1b\[[0-9;]*m", "", text)

text = tail_text(r"C:\mud\play-console.txt", 250000)
# last obvious exit
idx = text.lower().rfind("obvious exit")
print("last obvious idx", idx, "of", len(text))
if idx >= 0:
    start = max(0, idx - 1800)
    print("--- last room block ---")
    print(text[start:idx + 250])

# last look/move echoes
print("--- last command echoes ---")
echoes = list(re.finditer(r">> '([^']*)'", text))
for m in echoes[-25:]:
    print(m.group(1))

print("--- last score ---")
sidx = text.lower().rfind("you have died")
if sidx >= 0:
    print(text[max(0, sidx - 400):sidx + 200])
