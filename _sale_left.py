"""Show leftover sale items from the console. No commands."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-25000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
for needle in (">> 'look in backpack'", ">> 'inv'", "Suck", "refused", "You sell"):
    print("count", needle, plain.lower().count(needle.lower()) if needle != "You sell" else plain.count("You sell"))
idx = plain.rfind(">> 'look in backpack'")
print("--- bp ---")
print(plain[idx: idx + 900] if idx >= 0 else "no bp look")
idx = plain.rfind(">> 'inv'")
print("--- inv ---")
print(plain[idx: idx + 1200] if idx >= 0 else "no inv")
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
