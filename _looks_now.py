import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# last 30 command echoes
echoes = list(re.finditer(r">> '([^']*)'", plain))
print("RECENT")
for m in echoes[-25:]:
    print(m.group(1))
print("---LAST MOVE ROOM---")
# find last direction echo
dirs = {"north","south","east","west","northeast","northwest","southeast","southwest"}
last = None
for m in echoes:
    if m.group(1) in dirs:
        last = m
if last:
    print(plain[last.start():last.start()+500])
