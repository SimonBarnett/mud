from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((1040, 400, 1160, 500)).resize((480, 400), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 1040 <= r["x"] <= 1160 and 400 <= r["y"] <= 500:
        x = (r["x"] - 1040) * 4
        y = (r["y"] - 400) * 4
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline=(255, 0, 0))
        draw.text((x + 3, y), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-water.png")
print("saved")
