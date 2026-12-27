"""Show the sale replies. Sends no commands."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()
text = raw[-120000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", text).replace("39;49m", "")
at = text.rfind(">> 'sellbp 3 bright red apples'")
print(text[at:at+2500] if at >= 0 else "NO SELL ECHO")
print("---BP---")
bp = text.rfind(">> 'look in backpack'")
print(text[bp:bp+1800] if bp >= 0 else "NO BP")
print("---CMDS---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
