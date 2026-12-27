import re
from pathlib import Path

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'southwest'")
print(plain[idx:idx+1200])
print("---TAIL---")
print(plain[-600:])
print("CMDS")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
