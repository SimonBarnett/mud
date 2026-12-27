from PIL import Image, ImageDraw
import daftjunk_minimap as m

img = Image.open(r"C:\mud\daftjunk\Ankh-Morpork.png").convert("RGB")
crop = img.crop((880, 430, 1060, 560)).resize((720, 520), Image.NEAREST)
draw = ImageDraw.Draw(crop)
for r in m.rooms("Ankh-Morpork"):
    if 880 <= r["x"] <= 1060 and 430 <= r["y"] <= 560:
        x = (r["x"] - 880) * 4
        y = (r["y"] - 430) * 4
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), outline=(255, 0, 0))
        draw.text((x + 3, y), f"{r['x']},{r['y']}", fill=(160, 0, 0))
crop.save(r"C:\mud\_am-mortlake.png")
print("saved")
