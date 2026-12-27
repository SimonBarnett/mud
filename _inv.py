import hunt_loop as h

for cmd in ("inv", "look in backpack"):
    h.send(cmd, timeout=20)
text = h.console()
inv = text.rfind(">> 'inv'")
bp = text.rfind(">> 'look in backpack'")
print(h.plain(text[inv:bp if bp > inv else inv + 900]))
print("---")
print(h.plain(text[bp:])[:1600])
