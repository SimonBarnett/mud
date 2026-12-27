from PIL import Image
import daftjunk_minimap as m
import hunt_loop as h

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
box = (680, 420, 750, 490)
img.crop(box).resize((420, 420), Image.NEAREST).save(r"C:\mud\_ankh-chrono.png")
print("landmark", m.landmark(m.room_block(h.console())))
x, y = 606, 452
for direction in ("east", "east", "east", "east", "southeast"):
    nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(direction, "from", x, y, "->", None if not nxt else (nxt["x"], nxt["y"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
