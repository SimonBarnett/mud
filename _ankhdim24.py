import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("city", m.city_for(block))
print("genuan", m.city_for("like an incongruous Genuan castle on Grunefair"))
print("genua", m.city_for("You are in Genua"))
fix = m.locate(text)
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("east snap", m.snap("Ankh-Morpork", 396, 228, "east", "circle"))
