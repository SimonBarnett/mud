"""Print rooms around the shop entry and the current room. Sends no commands."""
import re
from pathlib import Path

import disc_db

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-250000:].decode("utf-8", "replace")
text = re.sub(r"\x1b\[[0-9;]*m", "", raw).replace("39;49m", "")
# All shop entries near the end
for match in re.finditer(r">> 'north'", text):
    chunk = text[match.end() : match.end() + 1200]
    if "shop has seen better days" in chunk.lower():
        before = text[max(0, match.start() - 1400) : match.start()]
        print("=== BEFORE SHOP NORTH ===")
        print(before[-900:])
        print("=== SHOP ===")
        print(chunk[:500])
        print()

at = text.lower().rfind("obvious exit")
print("=== CURRENT ===")
print(text[max(0, at - 650) : at + 240])
purpose, notes = disc_db.route_meta("Morpork")
print("META", purpose, notes)
steps = disc_db.load_route("Morpork")
print("STEP30", steps[29], "STEP31", steps[30], "STEP32", steps[31])
