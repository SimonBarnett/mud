"""Send one blank line and print any new console text."""
import time
from pathlib import Path

cmds = Path(r"C:\mud\cmds.txt")
console = Path(r"C:\mud\play-console.txt")
before = console.stat().st_size
with cmds.open("a", encoding="utf-8", newline="\n") as handle:
    handle.write("[[BLANK]]\n")
deadline = time.time() + 8
while time.time() < deadline:
    time.sleep(0.4)
    if console.stat().st_size > before + 8:
        time.sleep(0.8)
        break
text = console.read_bytes()[before:].decode("utf-8", errors="replace")
print("NEW", len(text))
print(text[-800:])
