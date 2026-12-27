"""Print the latest room block. Sends no commands."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-120000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
idx = plain.rfind("obvious exit")
print(plain[max(0, idx - 900): idx + 220])
print("--- last commands ---")
cmds = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("\n".join(cmds[-8:]))
print("console bytes", Path(r"C:\mud\play-console.txt").stat().st_size)
