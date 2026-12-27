import re
import time
from pathlib import Path

print("NOW", time.strftime("%H:%M:%S"))
print("CMDS", time.strftime("%H:%M:%S", time.localtime(Path(r"C:\mud\cmds.txt").stat().st_mtime)))
lines = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("TAIL")
print("\n".join(lines[-16:]))

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
# last room with exits after the speedwalk
idx = plain.rfind(">> 'spw'")
chunk = plain[idx:]
print("---LEAD---")
for m in re.finditer(r">> 'lead dobin'[\s\S]{0,220}", chunk):
    print(re.sub(r"\s+", " ", m.group(0))[:220])
    print("---")
print("---LAST LOOK---")
look = chunk.rfind(">> 'look'")
print(chunk[look:look+1400] if look >= 0 else "no look")
print("---HORSE---")
flat = re.sub(r"\s+", " ", chunk).lower()
print("blood bay", flat.count("blood bay"))
print("none of it", flat.count("having none of it"))
# last obvious exit block
at = chunk.lower().rfind("obvious exit")
print("---LAST EXITS---")
print(chunk[max(0, at-500):at+350])
print("---SKILLS HORSE?---")
# skills adventuring after lesson?
i = plain.rfind(">> 'skills adventuring.movement.riding.horse'")
print(plain[i:i+400] if i >= 0 else "no riding skills since")
