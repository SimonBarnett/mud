from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((560, 390, 700, 450)).resize((560, 240), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 560 <= r["x"] <= 700 and 390 <= r["y"] <= 450:
        px = (r["x"] - 560) * 4
        py = (r["y"] - 390) * 4
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140, 0, 0))
        print(r["x"], r["y"], r["kind"], r.get("name"))
crop.save(r"C:\mud\_am-prouts-annot2.png")
