"""Show the current room tail. Sends no MUD command."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-3500:].decode("utf-8", errors="replace")
print(re.sub(r"\x1b\[[0-9;]*m", "", raw)[-1800:])
