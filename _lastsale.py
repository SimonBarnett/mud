"""Print the latest loot sale and the backpack listing after it."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
at = text.lower().rfind("you sell")
print("last sell at", at)
print(text[max(0, at - 400) : at + 500] if at >= 0 else "no sale")
print("--- BP ---")
bp = text.lower().rfind("look in backpack")
print(text[bp : bp + 900] if bp >= 0 else "no backpack look")
