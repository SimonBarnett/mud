"""Print the maintenance return rooms. No commands."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-40000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
idx = plain.rfind(">> 'southwest'")
chunk = plain[idx:] if idx >= 0 else plain[-8000:]
for line in chunk.splitlines():
    s = line.strip()
    if s.startswith(">> ") or "obvious exit" in s.lower() or "hatchett" in s.lower() or "headquarters" in s.lower() or "forge" in s.lower() or "palace" in s.lower() or s.startswith("You "):
        print(s[:180])
