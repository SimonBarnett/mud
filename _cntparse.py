import spectator as s

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("NICK", s.containers_nickname(text))
print("ORDER", s.pack_order(text))
panels = s.hover_panels(text)
print("PANEL_ORDER", panels.get("packOrder"))
print("BAG", "grooming kit" in str((panels.get("packHtml") or {}).get("saddlebags", "")))
