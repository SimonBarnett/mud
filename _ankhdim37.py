import daftjunk_minimap as m
import hunt_loop as h
import _ankhhunt as hunt

text = h.console()
block = m.room_block(text)
print("forbidden", repr(hunt.forbidden(block)))
print("exits", h.exits_of(block))
fix = m.locate(text)
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("east", m.snap("Ankh-Morpork", int(fix["x"]), int(fix["y"]), "east", "circle") if fix.get("x") is not None else None)
