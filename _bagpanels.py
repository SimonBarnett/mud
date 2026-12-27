import json
import spectator as s

panels = s.hover_panels(s.console_text())
html = (panels.get("packHtml") or {}).get("saddlebags", "")
print("keys", sorted((panels.get("packParts") or {}).keys()))
print("item", "grooming kit" in html)
print("from", 'data-from="saddlebags"' in html)
print(html[:400])
