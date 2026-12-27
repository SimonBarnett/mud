from PIL import Image, ImageDraw
import daftjunk_minimap as m
import hunt_loop as h

print(" ".join(m.room_block(h.console()).split())[:220])
print({k: m.locate(h.console()).get(k) for k in ("map", "x", "y")})
img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
fix = m.locate(h.console())
x, y = int(fix["x"]), int(fix["y"])
box = (x - 40, y - 40, x + 50, y + 40)
pic = img.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST)
draw = ImageDraw.Draw(pic)
draw.rectangle(((40) * 4 - 4, 40 * 4 - 4, 40 * 4 + 4, 40 * 4 + 4), outline=(255, 0, 0))
pic.save(r"C:\mud\_ankh-here.png")
print("crop", box)
