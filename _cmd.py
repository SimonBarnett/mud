"""Send one command and print only the new lines."""
import sys
import time
from pathlib import Path

OUT = Path(r"D:\mud\play-console.txt")
CMDS = Path(r"D:\mud\cmds.txt")
cmd = " ".join(sys.argv[1:])
before = OUT.read_text(encoding="utf-8", errors="replace")
with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
    handle.write(cmd + "\n")
token = f">> {cmd!r}"
deadline = time.time() + 20
while time.time() < deadline:
    text = OUT.read_text(encoding="utf-8", errors="replace")
    fresh = text[len(before):] if text.startswith(before) else text[-2000:]
    if token in fresh and fresh.rstrip().endswith(">"):
        time.sleep(0.4)
        text = OUT.read_text(encoding="utf-8", errors="replace")
        fresh = text[len(before):] if text.startswith(before) else text[-2000:]
        at = fresh.rfind(token)
        print(fresh[at:] if at >= 0 else fresh)
        raise SystemExit(0)
    time.sleep(0.25)
print("WAIT")
text = OUT.read_text(encoding="utf-8", errors="replace")
print(text[len(before):] if text.startswith(before) else text[-1500:])
raise SystemExit(1)
