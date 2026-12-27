from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((540, 350, 680, 440)).resize((560, 360), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 540 <= r["x"] <= 680 and 350 <= r["y"] <= 440:
        px = (r["x"] - 540) * 4
        py = (r["y"] - 350) * 4
        draw.ellipse((px-4, py-4, px+4, py+4), outline=(255, 0, 0))
        draw.text((px+4, py-8), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-prouts-annot.png")
print("wrote")
