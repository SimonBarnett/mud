"""Check inventory panel text hides purse and carried. Sends no MUD command."""
from pathlib import Path

import spectator as s

sample = """You are unburdened (26%) by:
Holding : a cavalry sabre.
Wearing : a crested steel helm.
(under) : a large backpack.
Carrying : a grooming kit and a huge brown towel.
Your purse contains 4 Ankh-Morpork ten-dollars, 84 Ankh-Morpork dollars, 15
Ankh-Morpork half-dollars, 46 Ankh-Morpork ten-pence and 7 Ankh-Morpork pence.
"""
shown = s.inventory_worn_text(sample)
print("---SAMPLE---")
print(shown)
print("PURSE", "purse" in shown.lower())
print("HOLDING", "holding" in shown.lower())
print("CARRYING", "carrying" in shown.lower())
print("WEARING", "wearing" in shown.lower())

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
panels = s.hover_panels(text)
html = str(panels.get("invHtml") or "")
print("---LIVE HTML PURSE---", "purse contains" in html.lower())
print("---LIVE HTML CARRY---", "carrying" in html.lower() or "holding" in html.lower())
print("---CONTAINERS PURSE---")
print(panels.get("packParts", {}).get("purse"))
print("---CONTAINERS CARRIED---")
print(panels.get("packParts", {}).get("carried"))
print("---WORN---")
print(s.inventory_worn_text(str(panels.get("inv") or "")))
