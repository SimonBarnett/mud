from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((240, 80, 520, 280)).resize((560, 400), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 240 <= r["x"] <= 520 and 80 <= r["y"] <= 280 and r["kind"] == "circle":
        px = (r["x"] - 240) * 2
        py = (r["y"] - 80) * 2
        draw.ellipse((px-3, py-3, px+3, py+3), outline=(255, 0, 0))
        draw.text((px+3, py-8), f"{r['x']},{r['y']}", fill=(140, 0, 0))
        print(r["x"], r["y"])
crop.save(r"C:\mud\_am-edgeway-annot.png")
