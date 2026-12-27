from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((180, 280, 400, 420)).resize((660, 420), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 180 <= r["x"] <= 400 and 280 <= r["y"] <= 420:
        px = (r["x"] - 180) * 3
        py = (r["y"] - 280) * 3
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140, 0, 0))
        print(r["x"], r["y"], r["kind"], r.get("name"))
crop.save(r"C:\mud\_am-dimwell-annot.png")
