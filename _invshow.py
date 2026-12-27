"""Show the current spectator inventory text. Sends no MUD command."""
from pathlib import Path

import spectator as s

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
panels = s.hover_panels(text)
print("---INV---")
print(panels.get("inv"))
print("---HTML HAS PURSE---", "purse contains" in str(panels.get("invHtml") or "").lower())
print("---HTML HAS CARRY---", "carrying" in str(panels.get("invHtml") or "").lower() or "holding" in str(panels.get("invHtml") or "").lower())
print("---CARRIED---")
print(panels.get("packParts", {}).get("carried"))
print("---PURSE---")
print(panels.get("packParts", {}).get("purse"))
