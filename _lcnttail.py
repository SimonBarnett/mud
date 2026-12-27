"""Read the latest lcnt reply from the console. Sends no MUD command."""
import re
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
idx = text.rfind(">> 'lcnt'")
chunk = re.sub(r"\x1b\[[0-9;]*m", "", text[idx:] if idx >= 0 else "missing")
print(chunk[-2200:])
print("---CMDS---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
