import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'get 1 handful of oats from sack in backpack'")
print(plain[idx:idx+2500] if idx >= 0 else "NO GET")
print("---CMDS---")
lines = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("\n".join(lines[-8:]))
