"""Show the latest inventory purse lines and the spectator purse panel. Sends no MUD command."""
import json
import re
import socket
from pathlib import Path

import spectator as s

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", text)
at = plain.lower().rfind("your purse contains")
print("---CONSOLE---")
print(plain[at:at + 400] if at >= 0 else "missing")
inv = s.latest_inventory_reply(text)
print("---INV PURSE---")
if inv:
    iat = inv.lower().find("your purse contains")
    print(inv[iat:iat + 400] if iat >= 0 else inv[-300:])
else:
    print("no inv")
print("---PARSED---")
print(s.purse_from_inventory(inv or ""))
panels = s.hover_panels(text)
print("---PANEL---")
print(panels.get("packParts", {}).get("purse"))
print("---HTML---")
print(panels.get("packHtml", {}).get("purse"))
