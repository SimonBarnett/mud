"""Show the longest trashloot nickname commands already sent."""
from pathlib import Path

lines = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
hits = [line for line in lines if " as trashloot" in line or line.startswith("nickname ") and "trashloot" in line]
hits.sort(key=len)
print("count", len(hits))
for line in hits[-5:]:
    print(len(line), line[:80])
