"""Check dynamic containers parse against the live console. Sends no MUD command."""
import time
from pathlib import Path

import spectator as s

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
t0 = time.perf_counter()
nick = s.containers_nickname(text)
order = s.pack_order(text)
specs = s.container_specs(text)
panels = s.hover_panels(text)
elapsed = time.perf_counter() - t0
print("NICK", nick)
print("ORDER", order)
print("SPECS", [item[0] for item in specs])
print("PANEL_ORDER", panels.get("packOrder"))
print("PARTS", sorted((panels.get("packParts") or {}).keys()))
bag = str((panels.get("packHtml") or {}).get("saddlebags") or "")
print("BAG_KIT", "grooming kit" in bag)
print("ELAPSED", round(elapsed, 3))
print("CMDS", Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
