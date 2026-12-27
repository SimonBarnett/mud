import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("direction", m.last_direction(text))
print("block has edifice", "edifice" in block.lower())
print("block tail", " ".join(block.split())[-180:])
print("--- replay ---")
m._fix.update({"map": "", "x": None, "y": None, "room": ""})
m.replay(text)
print("after replay", m._fix.get("map"), m._fix.get("x"), m._fix.get("y"))
print("fix room edifice", "edifice" in (m._fix.get("room") or "").lower())
print("same block", block == m._fix.get("room"))
if m._fix.get("x") is not None:
    print("snap", m.snap(m._fix["map"], int(m._fix["x"]), int(m._fix["y"]), m.last_direction(text), m.prefer_kind(block)))
print("--- locate ---")
fix = m.locate(text)
print(fix)
