import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.find(">> 'teach me 25 levels of adventuring.movement.riding.horse from lanfear'")
print(plain[idx:idx+1600] if idx >= 0 else "NO LESSON")
print("---SKILLS AFTER---")
idx2 = plain.find(">> 'skills adventuring.movement.riding.horse'")
# first occurrence after lesson
idx2 = plain.find(">> 'skills", idx if idx >= 0 else 0)
print("next skills idx", idx2)
if idx2 >= 0:
    print(plain[idx2:idx2+700])
