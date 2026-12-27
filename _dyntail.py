"""Show the latest console commands after the spectator reload. Sends no MUD command."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-8000:].decode("utf-8", errors="replace")
print(re.sub(r"\x1b\[[0-9;]*m", "", raw)[-2500:])
print("---CMDS---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
