import daftjunk_minimap as m
from PIL import Image, ImageDraw

rooms = m.rooms("Ankh-Morpork")
print("nw rooms")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if r["x"] <= 420 and r["y"] <= 220:
        print(r["x"], r["y"], r["kind"], r.get("name"))
img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((80, 0, 360, 200)).resize((560, 400), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in rooms:
    if 80 <= r["x"] <= 360 and 0 <= r["y"] <= 200:
        px = (r["x"] - 80) * 2
        py = r["y"] * 2
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
crop.save(r"C:\mud\_am-rimward.png")
