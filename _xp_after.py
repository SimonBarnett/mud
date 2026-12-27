import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind("You finish learning 11 levels of adventuring.movement.riding.horse")
chunk = plain[idx:]
for needle in ("current experience", "guild points", "experience"):
    start = 0
    n = 0
    low = chunk.lower()
    while n < 4:
        i = low.find(needle, start)
        if i < 0:
            break
        print("---", needle, i)
        print(re.sub(r"\s+", " ", chunk[max(0, i-80):i+160]))
        start = i + len(needle)
        n += 1
print("CMDS TAIL")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-4:]))
