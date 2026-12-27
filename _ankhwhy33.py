import daftjunk_minimap as m
from PIL import Image, ImageDraw

print("rooms se")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 130 <= r["x"] <= 230 and 300 <= r["y"] <= 420:
        print(r["x"], r["y"], r["kind"], r.get("name"))
img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((100, 280, 240, 420)).resize((560, 560), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 100 <= r["x"] <= 240 and 280 <= r["y"] <= 420:
        px = (r["x"] - 100) * 4
        py = (r["y"] - 280) * 4
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140, 0, 0))
crop.save(r"C:\mud\_am-dimwell2.png")
