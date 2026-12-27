import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
low = plain.lower()
start = 0
while True:
    i = low.find("starts to follow", start)
    if i < 0:
        break
    print("---", i)
    print(plain[max(0, i-250):i+180])
    start = i + 1
print("==== stops ====")
start = 0
while True:
    i = low.find("stops following", start)
    if i < 0:
        break
    print("---", i)
    print(plain[max(0, i-200):i+160])
    start = i + 1
