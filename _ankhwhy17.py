import daftjunk_minimap as m

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
block = m.room_block(text)
print("dir", m.last_direction(text))
print("kind", m.prefer_kind(block))
print("shop", m.shop_match("Ankh-Morpork", block))
print("city", m.city_for(block))
# fresh locate internals
m._fix.update({"map": "", "x": None, "y": None, "room": ""})
print("locate", m.locate(text))
print("fix", m._fix["map"], m._fix["x"], m._fix["y"])
print("snap", m.snap("Ankh-Morpork", 620, 424, "northeast", m.prefer_kind(block)))
