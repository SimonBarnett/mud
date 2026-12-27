"""Append look directly because hunt_loop.send skips look while combat looks open."""
import time
from pathlib import Path

cmds = Path(r"C:\mud\cmds.txt")
console = Path(r"C:\mud\play-console.txt")
before = console.stat().st_size
with cmds.open("ab") as handle:
    handle.write(b"look\n")
deadline = time.time() + 15
text = ""
while time.time() < deadline:
    data = console.read_bytes()
    chunk = data[before:].decode("utf-8", errors="replace")
    if ">> 'look'" in chunk and "obvious exit" in chunk.lower():
        text = chunk
        break
    time.sleep(0.2)
else:
    data = console.read_bytes()
    text = data[before:].decode("utf-8", errors="replace")
import re
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
plain = re.sub(r"39;49m", "", plain)
print(plain)
